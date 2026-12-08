# Changelog

## Unreleased

## 0.3.2
- Report running memory dumps as consistent and detect BIOS metadata changes around atomic text-screen dumps.

- Expose the memory read, typed text, key chord, and floppy drive limits in the MCP tool definitions.

## 0.3.1
- Accept Enter and Return, case-insensitively, as aliases for the `ret` key in keyboard tools.

## 0.3.0
- Add dosbox_read_text_screen, returning the current text-mode screen as lines with cursor and mode.

## 0.2.1
- Reject arming `dosbox_break_on_next_exec` when QMP can rule out an attached GDB client and document its built-in DOS requirement.
- Document that `dosbox_pause` suspends GDB communication until the emulator resumes.

## 0.2.0
### Changed

- **Breaking:** pin the MCP Python SDK to 2.3.0 and migrate the stdio server and image responses to `MCPServer`.
- Keep expected request and QMP error details visible to MCP clients.

### Tests

- Cover current-protocol tool listing, status and image responses, invalid requests, and unavailable QMP backends.

## 0.1.3
### Documentation

- Document the Ghidra 12.2 / JDK 25 companion stack and the disposable DOSBox-X TraceRMI integration test.


## 0.1.2
- Document the maintained DOSBox-X remote-debug fork as the emulator dependency.

## 0.1.1
- Add bounded DOSBox-X QMP control, input, capture, memory, and state tools.
- Add host-side floppy image swapping for multi-disk guest workflows.
