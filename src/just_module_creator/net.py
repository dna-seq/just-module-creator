"""Outbound network. The only module in this package permitted to open a socket.

Everything here exists so that pacing, identity and the shared NCBI budget cannot
drift between clients. Two rules, both in CLAUDE.md §2:

* **No socket outside this module.** ``discovery.py`` composes ``HttpService``
  instances; the tool modules call those. Nobody constructs an ``httpx.Client``
  anywhere else.
* **No private upstream API.** Everything we need from ``just-dna-enricher`` is
  public — ``EutilsSettings.identity_params()``, ``PacingGate``, the injectable
  ``LookupClients``. We never reach for ``EutilsClient._get``.

The interesting part is ``ServiceGate``. Upstream's ``PacingGate`` is correct for
a single-threaded CLI and read-modify-writes ``last`` with no lock. Every tool
here runs its blocking work through ``anyio.to_thread.run_sync``, so two workers
can both observe the interval as elapsed and fire together — which is how a 3/s
budget becomes a 429. Serializing the wait fixes it without touching upstream.
"""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import anyio
import httpx
from anyio.to_thread import run_sync
from just_dna_enricher.clients import LookupClients
from just_dna_enricher.eutils import EutilsClient, EutilsSettings
from just_dna_enricher.expression import (
    ATLAS_CLIENT_AVAILABLE,
    AtlasUnavailable,
    ExpressionUnavailable,
    connect,
)
from just_dna_enricher.grch37 import Grch37Client, Grch37Settings
from just_dna_enricher.literature import CrossrefClient, EuropePmcClient
from just_dna_enricher.litvar import LitvarClient
from just_dna_enricher.locations import env_value
from just_dna_enricher.net import PacingGate, attempt_floor
from tenacity import RetryCallState, retry, retry_if_exception_type, wait_exponential_jitter

from just_module_creator.settings import DEFAULT_CONTACT_EMAIL, Settings

log = logging.getLogger(__name__)

#: Cap on a server-supplied ``Retry-After``. A service asking us to wait ten
#: minutes is telling us to go away, and blocking a tool call that long is worse
#: than reporting that the source could not answer.
MAX_RETRY_AFTER = 30.0

#: The backoff curve, used whenever the server did not name its own delay.
#: Same shape as the enricher's clients, so one deployment behaves consistently.
_JITTER = wait_exponential_jitter(multiplier=1.0, max=10.0)


@dataclass
class ServiceGate(PacingGate):
    """A ``PacingGate`` that stays correct when shared across worker threads.

    Upstream's ``wait()`` reads ``last``, sleeps, then writes it — safe under one
    thread and not under several. Holding a lock across the whole wait also gives
    us the property we actually want from a courtesy budget: one in-flight request
    per service at a time, spaced by ``interval``.

    ``clock`` and ``sleeper`` stay injectable, because that is how a test proves a
    3 s interval without taking 3 s.
    """

    lock: threading.Lock = field(default_factory=threading.Lock, repr=False, compare=False)

    def wait(self) -> None:
        with self.lock:
            super().wait()


#: Seconds between Atlas requests on the gate we inject. Upstream's own default is zero "on a
#: measurement" (`atlas_client.ATLAS_REQUEST_INTERVAL`) and it asks an injecting caller to choose;
#: we keep theirs. Not imported from there because that module is the guarded half of the
#: `atlas` extra; `tests/test_passes.py` compares the two.
ATLAS_INTERVAL = 0.0


class QueryStopped(Exception):
    """The caller stopped the tool; raised from a gate so the query ends before its next request."""


@dataclass
class StoppableGate(ServiceGate):
    """A ``ServiceGate`` that refuses the next request once ``stop`` is set (RM153).

    Upstream's Atlas client waits on its gate before every attempt, the next page included,
    and an exception from ``wait()`` is neither retried nor translated (compiler S210's answer:
    "lean on it"). So setting ``stop`` from the event loop ends a running interval query at
    its next page, and what it had collected is dropped with it.
    """

    stop: threading.Event = field(default_factory=threading.Event, repr=False, compare=False)

    def wait(self) -> None:
        if self.stop.is_set():
            raise QueryStopped("the caller stopped this query before its next request")
        super().wait()


def new_atlas_client(gate: StoppableGate) -> Any:
    """Upstream's Atlas client on a gate the tool can stop, or None to let upstream refuse.

    None when no client can be built (no ``ALPHAGENOME_API_KEY``, no ``atlas`` bindings):
    ``enrich_expression`` then refuses with its own message before any query. The key is
    read as upstream's own connect reads it, through public ``env_value``. A handshake that
    fails is upstream's ``ExpressionUnavailable``, the error its own connect would raise.
    """
    key = env_value("ALPHAGENOME_API_KEY") or ""
    if not ATLAS_CLIENT_AVAILABLE or not key:
        return None
    try:
        return connect(key, gate=gate)
    except AtlasUnavailable as exc:
        raise ExpressionUnavailable(f"the Atlas did not answer the handshake: {exc}") from exc


class LazyAtlasClient:
    """Upstream's Atlas client, connected at its first query rather than when it is built.

    RM178: `connect` is a TLS handshake (30 s when the Atlas is slow), and upstream's AVI check
    decides from the knot table, offline, whether any variant straddles the threshold and
    whether the cap refuses. A client connected up front spent the handshake on runs that
    asked nothing. A failed handshake is kept and raised again, as a fresh `AtlasUnavailable`
    carrying it as cause, for every later query, so it costs once; upstream reads it as
    could-not-ask for that variant. `failure` holds it for the caller's report.
    """

    def __init__(self, connect_now: Callable[[], Any]) -> None:
        self._connect_now = connect_now
        self._client: Any = None
        self._lock = threading.Lock()
        self.failure: AtlasUnavailable | None = None

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)
        return getattr(self._connected(), name)

    def _connected(self) -> Any:
        with self._lock:
            if self._client is None:
                if self.failure is not None:
                    raise AtlasUnavailable(str(self.failure)) from self.failure
                try:
                    self._client = self._connect_now()
                except AtlasUnavailable as exc:
                    self.failure = exc
                    raise
            return self._client


def lazy_atlas_client(gate: StoppableGate) -> LazyAtlasClient | None:
    """A client that connects on first use, or None when none could be built.

    None on the same conditions as `new_atlas_client` (no ``ALPHAGENOME_API_KEY``, no
    ``atlas`` bindings), decided without a request, so upstream's own no-client branch speaks.
    """
    key = env_value("ALPHAGENOME_API_KEY") or ""
    if not ATLAS_CLIENT_AVAILABLE or not key:
        return None
    return LazyAtlasClient(lambda: connect(key, gate=gate))


async def until_stopped[T](gate: StoppableGate, work: Callable[[], T]) -> T:
    """Run `work` on a worker thread; a cancelled caller ends its Atlas query at the next page.

    RM153: `run_sync`'s default waits for the thread, so a stopped task held its query (5.3
    to 8.9 GB in 95 s, F259). Abandoning the thread lets the cancellation unwind here at
    once, and setting the gate's `stop` makes the thread's next request raise, which upstream
    neither retries nor translates (S210): it leaves `score_interval` before anything is
    written. A query whose last page had already come back still writes.
    """
    try:
        return await run_sync(work, abandon_on_cancel=True)
    except anyio.get_cancelled_exc_class():
        gate.stop.set()
        raise


def _retry_after_seconds(response: httpx.Response) -> float | None:
    """The server's own ``Retry-After``, in seconds, when it gave a usable one.

    Only the delta-seconds form is honoured. The HTTP-date form is legal but rare
    on these APIs, and parsing it wrong would be worse than ignoring it — we fall
    back to the caller's own backoff, which is never *less* polite.
    """
    raw = response.headers.get("Retry-After")
    if not raw or not raw.strip().isdigit():
        return None
    return min(float(raw.strip()), MAX_RETRY_AFTER)


class ServiceUnavailable(RuntimeError):
    """A source could not answer. Carries the reason, never a false negative.

    Raised rather than returned because every caller turns it into the same
    thing: a ``SourceStatus`` with ``results=None``. What must never happen is
    a source that failed being rendered as a source that found nothing.
    """

    def __init__(self, source: str, reason: str, *, rate_limited: bool = False) -> None:
        super().__init__(f"{source}: {reason}")
        self.source = source
        self.reason = reason
        self.rate_limited = rate_limited


class _Throttled(Exception):
    """A 429 or 5xx: worth retrying, and it may carry the server's own delay.

    An exception rather than a return value because tenacity retries on
    exceptions, and reusing its machinery is the point.
    """

    def __init__(self, response: httpx.Response) -> None:
        super().__init__(f"HTTP {response.status_code}")
        self.status_code = response.status_code
        self.retry_after = _retry_after_seconds(response)


def _wait_honouring_retry_after(retry_state: RetryCallState) -> float:
    """Exponential jitter, overridden by the server's own ``Retry-After``.

    A service that tells us when to come back knows better than our backoff curve,
    and ignoring it is how a polite-pool guest becomes a blocked one.
    """
    outcome = retry_state.outcome
    exc = outcome.exception() if outcome is not None else None
    if isinstance(exc, _Throttled) and exc.retry_after is not None:
        return exc.retry_after
    return _JITTER(retry_state)


@dataclass
class HttpService:
    """One outbound service: base URL, pacing gate, and a reused connection pool.

    Built by ``discovery.py`` from a ``SourceSpec``; the gate is passed in rather
    than created here so that two services sharing a budget (our PubMed search and
    the enricher's ``EutilsClient``) can share one gate.
    """

    name: str
    base_url: str
    gate: ServiceGate
    timeout: float = 30.0
    headers: dict[str, str] = field(default_factory=dict)
    _client: httpx.Client | None = field(default=None, repr=False)

    def _http(self) -> httpx.Client:
        if self._client is None:
            self._client = httpx.Client(
                timeout=self.timeout, follow_redirects=True, headers=self.headers
            )
        return self._client

    def close(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None

    def get(self, path: str, params: dict[str, Any] | None = None) -> httpx.Response:
        """One paced GET. Raises ``ServiceUnavailable`` rather than an httpx error.

        Callers turn that into a ``SourceStatus`` with ``results=None``, which is
        the whole point: a source that failed must never render as a source that
        found nothing.
        """
        try:
            return self._get(path, params)
        except _Throttled as exc:
            raise ServiceUnavailable(
                self.name, f"HTTP {exc.status_code}", rate_limited=exc.status_code == 429
            ) from exc
        except httpx.HTTPStatusError as exc:
            # A 4xx that is not 429: the request was wrong. Not retried, because
            # repeating it only spends someone else's budget.
            raise ServiceUnavailable(self.name, f"HTTP {exc.response.status_code}") from exc
        except httpx.HTTPError as exc:
            raise ServiceUnavailable(self.name, f"{type(exc).__name__}: {exc}") from exc

    def probe(self, path: str, params: dict[str, Any] | None = None) -> httpx.Response:
        """A paced GET whose 4xx is an ANSWER rather than a failure.

        `get` turns every 4xx into `ServiceUnavailable`, which is right when a 4xx
        means the request was wrong. It is wrong for an object store: Springer's
        ESM host answers a key that does not exist with **403**, so on that host a
        4xx is the negative result we asked for, and raising would report "the
        source is unavailable" for a file the publisher simply never posted.

        Throttling and 5xx still retry exactly as in `get` — the difference is
        only what happens to a 4xx that survives them.
        """
        return self._tolerant("GET", path, params)

    def head(self, path: str, params: dict[str, Any] | None = None) -> httpx.Response:
        """`probe`, as a HEAD: whether an object exists and how big it is, without the body.

        An existence check on an object store must not download the object. A GET
        probe fetched a 19 MB workbook to read one `content-length` header.
        """
        return self._tolerant("HEAD", path, params)

    def _tolerant(self, method: str, path: str, params: dict[str, Any] | None) -> httpx.Response:
        try:
            return self._get(path, params, tolerate_client_error=True, method=method)
        except _Throttled as exc:
            raise ServiceUnavailable(
                self.name, f"HTTP {exc.status_code}", rate_limited=exc.status_code == 429
            ) from exc
        except httpx.HTTPError as exc:
            raise ServiceUnavailable(self.name, f"{type(exc).__name__}: {exc}") from exc

    @retry(
        stop=attempt_floor(3),
        wait=_wait_honouring_retry_after,
        retry=retry_if_exception_type((httpx.TransportError, httpx.TimeoutException, _Throttled)),
        reraise=True,
    )
    def _get(
        self,
        path: str,
        params: dict[str, Any] | None,
        *,
        tolerate_client_error: bool = False,
        method: str = "GET",
    ) -> httpx.Response:
        """The retried attempt. Same shape as the enricher's own clients.

        `attempt_floor` rather than `stop_after_attempt` so a deployment can raise
        the count with the same variable that governs upstream's nine clients —
        safe because the gate paces *before* each retry, so an extra attempt
        spends a slot of the budget rather than bursting past it.
        """
        # An absolute URL is taken as it is. Joined onto `base_url`, a Europe PMC link
        # passed to the ESM service became `https://static-content.springer.com/https://…`
        # and answered 404, which is how `fetch_supplementary` could fetch from no other
        # host (`F114`).
        if path.startswith(("http://", "https://")):
            url = path
        else:
            url = f"{self.base_url.rstrip('/')}/{path.lstrip('/')}" if path else self.base_url
        self.gate.wait()
        response = self._http().request(method, url, params=params)
        if response.status_code == 429 or response.status_code >= 500:
            raise _Throttled(response)
        if not tolerate_client_error:
            response.raise_for_status()
        return response


@dataclass
class NetworkServices:
    """The shared client set, built once per server and closed at shutdown.

    Upstream's ``LookupClients`` docstring is explicit that a fresh set per
    question "discards the rate-limit state that keeps gnomAD from refusing us"
    and reopens a connection for a single request — so it is held here and passed
    into every upstream call rather than defaulted.

    The NCBI gate is shared between the enricher's ``EutilsClient`` and our own
    PubMed search service. That sharing is the whole point: two independently
    correct 3/s clients against one IP is a 6/s client.
    """

    settings: Settings
    ncbi_gate: ServiceGate
    lookup_clients: LookupClients
    eutils_settings: EutilsSettings
    grch37: Grch37Client
    #: LitVar's pacing, held for the server's life. The client itself is built per call
    #: (`litvar()`), because upstream's caches its answers for its own lifetime.
    litvar_gate: ServiceGate
    #: Opened on the first LitVar call, never at build time: building the server opens nothing.
    _litvar_http: httpx.Client | None = field(default=None, repr=False)
    _extra: list[HttpService] = field(default_factory=list, repr=False)

    def enrich_clients(self) -> dict[str, Any]:
        """The clients every upstream `enrich` call takes from this server (0.9, RM404).

        `clients` carries the server's `EutilsClient`, so the run's dbSNP placement witness
        and rsID merge check spend the NCBI budget `ncbi_gate` paces, not a second one.
        Its unset fields (`ensembl`, `gnomad`) are built and closed by the run, as with no
        bundle, so a `sequences` proxy still reaches the resolver the run builds.
        `grch37_client` is the server's one GRCh37 client, shared with `lookup_old_assembly`.
        `enrich` closes no client it is given. `rsid_index` is not passed: given, it is the
        only place looked, which would bypass `JUST_DNA_ENSEMBL_RSID_INDEX_CACHE`.
        """
        return {"clients": self.lookup_clients, "grch37_client": self.grch37}

    def register(self, service: HttpService) -> HttpService:
        """Track a service so shutdown closes its pool."""
        self._extra.append(service)
        return service

    def contact_email(self) -> str:
        """The polite-pool contact. Always set — see ``build_services``.

        Resolved once at build time as ``JMC_USER_EMAIL`` → the enricher's
        ``JUST_DNA_CONTACT_EMAIL`` → :data:`~just_module_creator.settings.\
DEFAULT_CONTACT_EMAIL`, so a source needing a contact can no longer report itself
        unavailable for want of one.

        **Still never an invented address.** The rule was never "prefer None" — it
        is that an address we made up misattributes our traffic to a real person.
        The default is the project's own, supplied by its owner. What it costs is
        attribution: unset means everyone shares one identity, and both the rate
        limit and any abuse report land there, which is why ``JMC_USER_EMAIL`` goes
        first and ``.env.template`` asks for it.
        """
        return self.eutils_settings.email or DEFAULT_CONTACT_EMAIL

    def litvar(self) -> LitvarClient:
        """Upstream's LitVar client for one call, on the server's gate and connection.

        Not held: `LitvarClient` caches every node it read for as long as it lives
        ("per-run, per-client"), so a server-lifetime client would answer a later call
        from an earlier one's reading. The pacing state that must survive is the gate.
        """
        if self._litvar_http is None:
            self._litvar_http = new_litvar_http(self.contact_email())
        return LitvarClient(client=self._litvar_http, gate=self.litvar_gate)

    def close(self) -> None:
        for service in self._extra:
            service.close()
        self._extra.clear()
        self.lookup_clients.close()
        self.grch37.close()
        if self._litvar_http is not None:
            self._litvar_http.close()
            self._litvar_http = None


def new_grch37_client() -> Grch37Client:
    """Upstream's GRCh37 client behind a `ServiceGate`, at upstream's own interval.

    The server holds one, as upstream asks, and tools reach it from worker threads, which
    is what `ServiceGate`'s lock is for. A function so a test can hand the server one over a
    mock transport.
    """
    return Grch37Client(gate=ServiceGate(interval=Grch37Settings().interval))


def litvar_gate(ncbi_gate: ServiceGate) -> ServiceGate:
    """LitVar's gate: NCBI's unkeyed budget, shared with E-utilities when that is unkeyed too.

    LitVar is NCBI's and its requests carry no API key, so NCBI's three-a-second ceiling
    for keyless traffic applies to it. Without a key E-utilities runs on that same ceiling
    from the same address, so the two share one gate and one budget. With a key
    E-utilities runs ten a second on the key's budget, which a keyless LitVar request does
    not get, so LitVar keeps a gate of its own at the keyless interval. The interval is
    upstream's, read through public `EutilsSettings` with the key set empty.
    """
    keyless = EutilsSettings(api_key="", email=DEFAULT_CONTACT_EMAIL).min_request_interval
    if keyless is None:  # derived in __post_init__ whenever it is not given
        raise RuntimeError("EutilsSettings derived no request interval for keyless traffic")
    if ncbi_gate.interval >= keyless:
        return ncbi_gate
    return ServiceGate(interval=keyless)


def new_litvar_http(contact: str) -> httpx.Client:
    """The connection LitVar is asked over, named as ours. A function so a test can swap it."""
    return httpx.Client(
        follow_redirects=True,
        headers={"User-Agent": f"just-module-creator (mailto:{contact})"},
    )


def build_services(settings: Settings) -> NetworkServices:
    """Construct the shared client set. Opens no connection until first use.

    Safe to call at server build time: every client here is lazy, so importing or
    constructing the server still touches no network.
    """
    # Ours first, then upstream's, then the project default. Passing `None` when
    # JMC_USER_EMAIL is unset is the load-bearing part: `__post_init__` only reads
    # JUST_DNA_CONTACT_EMAIL when `email is None`, so upstream's precedence is
    # inherited rather than restated here, and the default lands last.
    eutils_settings = EutilsSettings(email=(settings.user_email or "").strip() or None)
    if not eutils_settings.email:
        eutils_settings.email = DEFAULT_CONTACT_EMAIL
    # `min_request_interval` is derived in EutilsSettings.__post_init__ from
    # whether NCBI_API_KEY is present (1/3 s unkeyed, 1/10 s keyed). Read it
    # rather than restating the numbers, so upstream owns the policy.
    interval = eutils_settings.min_request_interval or 0.34
    ncbi_gate = ServiceGate(interval=interval)

    clients = LookupClients(
        eutils=EutilsClient(settings=eutils_settings, gate=ncbi_gate),
        europepmc=EuropePmcClient(),
        crossref=CrossrefClient(),
    )
    # Log which step supplied the contact, not merely that one exists: "default"
    # is the state an operator wants to notice, because it means their traffic is
    # pooled with everyone else's.
    contact_origin = (
        "JMC_USER_EMAIL"
        if (settings.user_email or "").strip()
        else "project default"
        if eutils_settings.email == DEFAULT_CONTACT_EMAIL
        else "JUST_DNA_CONTACT_EMAIL"
    )
    log.debug(
        "Network services built (ncbi interval=%.3fs, contact from %s, s2 key=%s)",
        interval,
        contact_origin,
        "set" if settings.semantic_scholar_key() else "unset",
    )
    return NetworkServices(
        settings=settings,
        ncbi_gate=ncbi_gate,
        lookup_clients=clients,
        eutils_settings=eutils_settings,
        grch37=new_grch37_client(),
        litvar_gate=litvar_gate(ncbi_gate),
    )
