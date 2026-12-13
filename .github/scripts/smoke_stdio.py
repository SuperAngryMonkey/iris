"""Smoke-test an *installed* iris-mcp wheel.

Usage: smoke_stdio.py <console-script> <expected-version>

Run it with the venv's python, from a directory that is not the repo checkout,
so `import server` resolves to the installed wheel and not ./server.py.
"""
import asyncio
import os
import sys
import sysconfig

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

script, expected_version = sys.argv[1:3]

# The scope guarantee only means something with the send flag unset.
assert "IRIS_ENABLE_SEND" not in os.environ, "IRIS_ENABLE_SEND must be unset"

import server  # noqa: E402  (the installed module)

assert server.__file__.startswith(sysconfig.get_paths()["purelib"]), (
    f"imported {server.__file__}, not the installed wheel"
)
assert server.SCOPES == ["Mail.ReadWrite"], f"unexpected SCOPES: {server.SCOPES}"
assert server.__version__ == expected_version, (server.__version__, expected_version)

# Every iris_* function defined in the module must be registered as a tool,
# except iris_send_draft, which must be absent without IRIS_ENABLE_SEND.
defined = {
    n for n, v in vars(server).items() if n.startswith("iris_") and callable(v)
}
registered = {t.name for t in asyncio.run(server.mcp.list_tools())}
assert "iris_send_draft" not in defined | registered, "send tool present by default"
assert defined == registered, (
    f"defined but not registered: {sorted(defined - registered)}; "
    f"registered but not defined: {sorted(registered - defined)}"
)


async def over_stdio() -> None:
    params = StdioServerParameters(command=script, args=[])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            info = init.serverInfo
            assert info.name == "iris", info.name
            assert info.version == expected_version, (
                f"serverInfo.version {info.version!r} != package {expected_version!r}"
            )
            names = {t.name for t in (await session.list_tools()).tools}
            assert names == registered, sorted(names ^ registered)
            print(f"{info.name} {info.version}: {len(names)} tools over stdio")


asyncio.run(over_stdio())
print(f"SCOPES={server.SCOPES}")
