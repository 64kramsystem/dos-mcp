"""MCP server construction."""

from __future__ import annotations

import asyncio
from typing import Annotated

from mcp.server.mcpserver import Image, MCPServer
from pydantic import Field

from .config import Settings
from .qmp import QmpClient
from .tools import (
    MAX_INLINE_MEMORY_READ,
    MAX_KEY_CHORD,
    MAX_MEMORY_ADDRESS,
    MAX_MEMORY_READ,
    MAX_TYPED_TEXT,
    break_on_next_exec,
    capture_screen,
    key_event,
    load_state,
    pause,
    read_memory,
    read_text_screen,
    reset,
    resume,
    save_state,
    send_keys,
    status,
    swap_floppy,
    type_text,
)


def create_server(settings: Settings, client: QmpClient | None = None) -> MCPServer:
    """Create the stdio server without opening the QMP connection."""

    qmp = client or QmpClient(settings.qmp_port, settings.qmp_timeout)
    server = MCPServer("dos-mcp")

    @server.tool()
    async def dosbox_status() -> dict[str, object]:
        """Report DOSBox-X run and debugger state."""

        return await asyncio.to_thread(status, qmp)

    @server.tool()
    async def dosbox_pause() -> dict[str, object]:
        """Pause DOSBox-X execution through QMP.

        The GDB stub is unresponsive during a QMP pause. Call dosbox_resume
        before using GDB.
        """

        return await asyncio.to_thread(pause, qmp)

    @server.tool()
    async def dosbox_resume() -> dict[str, object]:
        """Resume DOSBox-X execution."""

        return await asyncio.to_thread(resume, qmp)

    @server.tool()
    async def dosbox_reset(dos_only: bool = False) -> dict[str, object]:
        """Reset the DOS guest, optionally without a full machine reset."""

        return await asyncio.to_thread(reset, qmp, dos_only=dos_only)

    @server.tool()
    async def dosbox_swap_floppy(
        drive: Annotated[int, Field(ge=0, le=1)] = 0,
    ) -> dict[str, object]:
        """Advance the mounted floppy image in A: (0) or B: (1)."""

        return await asyncio.to_thread(swap_floppy, qmp, drive=drive)

    @server.tool()
    async def dosbox_break_on_next_exec(enabled: bool = True) -> dict[str, object]:
        """Arm or clear a GDB stop at the next built-in DOS EXEC entry point.

        Arming requires DOSBox-X's built-in DOS and an attached GDB client.
        QMP status does not report the active DOS kernel. Its debugger activity
        flag covers both GDB and DOSBox-X's interactive debugger.
        """

        return await asyncio.to_thread(break_on_next_exec, qmp, enabled=enabled)

    @server.tool()
    async def dosbox_send_keys(
        keys: Annotated[list[str], Field(min_length=1, max_length=MAX_KEY_CHORD)],
    ) -> dict[str, object]:
        """Tap a chord of QKeyCode names.

        Enter and Return are case-insensitive aliases for ret.
        """

        return await asyncio.to_thread(send_keys, qmp, keys)

    @server.tool()
    async def dosbox_key_event(key: str, down: bool) -> dict[str, object]:
        """Press or release a QKeyCode key.

        Enter and Return are case-insensitive aliases for ret.
        """

        return await asyncio.to_thread(key_event, qmp, key, down=down)

    @server.tool()
    async def dosbox_type_text(
        text: Annotated[
            str,
            Field(
                description=f"Up to {MAX_TYPED_TEXT} characters "
                "after newline normalization."
            ),
        ],
        press_enter: bool = False,
    ) -> dict[str, object]:
        """Type paced US-ASCII text while the guest actively consumes input."""

        return await asyncio.to_thread(type_text, qmp, text, press_enter=press_enter)

    @server.tool()
    async def dosbox_read_memory(
        address: Annotated[int, Field(ge=0, le=MAX_MEMORY_ADDRESS)],
        size: Annotated[
            int,
            Field(
                ge=1,
                le=MAX_MEMORY_READ,
                description=f"Inline reads allow up to {MAX_INLINE_MEMORY_READ} bytes. "
                "Larger reads require output_path.",
            ),
        ],
        output_path: str | None = None,
        overwrite: bool = False,
        allow_running: bool = False,
    ) -> dict[str, object]:
        """Read physical memory within the QMP address range.

        Each dump is read on the emulation thread and is consistent while running.
        Unmapped bytes are indistinguishable from zero.
        """

        return await asyncio.to_thread(
            read_memory,
            qmp,
            address,
            size,
            output_path=output_path,
            overwrite=overwrite,
            allow_running=allow_running,
        )

    @server.tool()
    async def dosbox_read_text_screen() -> dict[str, object]:
        """Read text-mode lines while running.

        Consistency indicates whether BIOS metadata matched before and after the
        atomic screen dump; changes that revert between reads cannot be detected.
        """

        return await asyncio.to_thread(read_text_screen, qmp)

    @server.tool()
    async def dosbox_capture_screen() -> Image:
        """Capture the current DOSBox-X display as an MCP PNG image."""

        data = await asyncio.to_thread(capture_screen, qmp)
        return Image(data=data, format="png")

    @server.tool()
    async def dosbox_save_state(
        path: str, overwrite: bool = False
    ) -> dict[str, object]:
        """Save emulator state to an absolute host path."""

        return await asyncio.to_thread(save_state, qmp, path, overwrite=overwrite)

    @server.tool()
    async def dosbox_load_state(path: str) -> dict[str, object]:
        """Load emulator state from an existing absolute host path."""

        return await asyncio.to_thread(load_state, qmp, path)

    return server
