"""`place_logo`: put an image somebody made into a spec directory as its logo (RM164).

The image itself is made outside this server: Codex draws it with its own image tool, and on a
host without one the author brings it from wherever they make pictures. What this layer owes is
the part no upstream surface checks and a hand copy gets wrong: the bytes are an image of a kind
the compiler accepts, there is one logo spelling and not two (`jpeg` silently beats `png` at
discovery), an existing logo is kept unless the author asked for a new one, a replaced logo is
captured and read back first, and the move is in `logs/authoring.log`. The prompt rules live in
`skills/module-logo/GUIDE.md`; nothing here generates an image or calls a service.
"""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime

from anyio.to_thread import run_sync
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations

from just_module_creator import logo, overrides
from just_module_creator.logging_setup import get_logger
from just_module_creator.models import LogoPlacement
from just_module_creator.settings import Settings
from just_module_creator.tools._shared import resolve_dir, resolve_source
from just_module_creator.tools.provenance import append_move
from just_module_creator.tools.refresh import capture_dir

log = get_logger()

SPEC_FILE = "module_spec.yaml"

#: How much of a prompt the published log line keeps.
PROMPT_CHARS = 400


def _digest(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def log_line(
    facts: logo.ImageFacts, name: str, replaced: list[bytes], made_by: str, prompt: str, reason: str
) -> str:
    """The one line a placed logo publishes. Never a path: the log travels with the module."""
    said = " ".join(prompt.split())[:PROMPT_CHARS]
    why = " ".join(reason.split())
    parts = [
        f"{overrides.utc_now()} logo {name} {facts.sha256}",
        f"{facts.width}x{facts.height} {facts.kind}{' alpha' if facts.has_alpha else ''}",
        f"size={facts.size}",
        *(f"replaced {_digest(old)}" for old in replaced),
        f"made_by={' '.join(made_by.split())}",
    ]
    if said:
        parts.append(f'prompt="{said}"')
    if why:
        parts.append(f"({why})")
    return " ".join(parts)


def register_logo(mcp: FastMCP, settings: Settings) -> None:
    """Register `place_logo`."""

    # RM164. The person, 2026-12-21: "Anton also nagged me about report icons ... It was done
    # using nanobanana. Investigate how it was done, take the prompt, replicate here". -lite's
    # agno tool called Gemini itself; the default built here (put to the person the same day)
    # calls no image service: Codex generates with its own tool and Claude Code has none, so the
    # server's half is the placement, which is the same on both hosts. A Gemini-calling tool was
    # option 2, with a key, an outside service and Pillow as its costs. No trim: see `logo.py`.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Place an image as the module's logo, checked and logged",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=False,
            open_world_hint=False,
        )
    )
    async def place_logo(
        spec_dir: str,
        image_path: str,
        made_by: str,
        prompt: str = "",
        replace: bool = False,
        reason: str = "",
    ) -> LogoPlacement:
        """Copy the image at `image_path` into `spec_dir` as its logo (`logo.png`, or `logo.jpg`
        for a JPEG), after reading its bytes: anything but a PNG or a JPEG is refused, whatever
        its name. Offline; generates nothing (`module-logo` says how to get the image).

        An existing logo is kept: the call refuses unless `replace=true`, which the author's ask
        or a changed topic justifies (say which in `reason`). Each replaced file is copied
        outside the spec directory and read back before it is removed, so one spelling remains.
        `made_by` (who or what drew it) and `prompt` go into `logs/authoring.log`, which
        publishes with every compile: a tool or a name, and the theme, never a path or a paste.
        Warnings name a picture worth a second look (not square, tiny, heavy, a JPEG); none
        refuses. A compile ships it as `manifest.logo` and moves no digest; a published version
        takes it through `registry_amend_version(logo_path=...)`.
        """
        target = resolve_dir(spec_dir, settings)
        if not (target / SPEC_FILE).is_file():
            raise ToolError(f"{target.name} has no {SPEC_FILE}; a logo goes beside it.")
        source = resolve_source(image_path, settings)
        if not source.is_file():
            raise ToolError(f"{source} is a directory; name the image file.")
        if not made_by.strip():
            raise ToolError("Say who or what made the image (`made_by`): a tool or a name.")
        if replace and not reason.strip():
            raise ToolError("Replacing a logo needs a `reason`: the author's ask, or what changed.")

        data = await run_sync(source.read_bytes)
        result = LogoPlacement()
        present = logo.existing_logos(target)
        result.present = [p.name for p in present]
        try:
            facts = logo.describe(data)
            name = logo.target_name(facts.kind)
        except logo.NotALogo as exc:
            result.refused = f"{exc} Nothing was written."
            return result
        result.kind, result.width, result.height = facts.kind, facts.width, facts.height
        result.has_alpha, result.size, result.sha256 = facts.has_alpha, facts.size, facts.sha256
        result.warnings = logo.warnings_for(facts)

        if [p.name for p in present] == [name] and _digest(present[0].read_bytes()) == facts.sha256:
            result.placed = name
            result.next_step = "That image is already the logo; nothing was written or logged."
            return result
        if present and not replace:
            ships = present[0].name
            result.refused = (
                f"{target.name} already has a logo ({', '.join(result.present)}; a compile ships "
                f"{ships}). An existing logo stays unless the author asks for a new one or the "
                "topic changed: then call again with replace=true and say which in `reason`. "
                "Nothing was written."
            )
            return result

        def write() -> LogoPlacement:
            old = [p.read_bytes() for p in present]
            if present:
                directory = capture_dir(settings, target, "logo")
                directory.mkdir(parents=True, exist_ok=True)
                stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
                for path, before in zip(present, old, strict=True):
                    kept = directory / f"{stamp}-{path.name}"
                    kept.write_bytes(before)
                    if _digest(kept.read_bytes()) != _digest(before):
                        result.refused = (
                            f"The capture of {path.name} at {kept} did not read back "
                            "byte-identical, so nothing was replaced."
                        )
                        return result
                    result.captures.append(str(kept))
                for path in present:
                    path.unlink()
                    result.replaced.append(path.name)
            placed = target / name
            placed.write_bytes(data)
            if _digest(placed.read_bytes()) != facts.sha256:
                raise ToolError(f"{name} did not read back as the bytes written.")
            result.placed = name
            line = log_line(facts, name, old, made_by, prompt, reason)
            result.logged_to = str(append_move(target, line))
            result.next_step = (
                f"A compile ships {name} as `manifest.logo`; it moves no digest. A version already "
                f"published takes it through `registry_amend_version(logo_path=...)` naming "
                f"{placed}, no new version needed."
            )
            return result

        placed = await run_sync(write)
        log.info("logo %s %s replaced=%d", placed.placed, facts.sha256, len(placed.replaced))
        return placed
