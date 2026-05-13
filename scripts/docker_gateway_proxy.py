import asyncio
import os

LISTEN_HOST = os.getenv("GATEWAY_PROXY_LISTEN_HOST", "172.17.0.1")
LISTEN_PORT = int(os.getenv("GATEWAY_PROXY_LISTEN_PORT", "8642"))
TARGET_HOST = os.getenv("GATEWAY_PROXY_TARGET_HOST", "127.0.0.1")
TARGET_PORT = int(os.getenv("GATEWAY_PROXY_TARGET_PORT", "8642"))


async def handle(client_reader: asyncio.StreamReader, client_writer: asyncio.StreamWriter) -> None:
    try:
        target_reader, target_writer = await asyncio.open_connection(TARGET_HOST, TARGET_PORT)
    except Exception:
        client_writer.close()
        await client_writer.wait_closed()
        return

    async def pipe(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            while True:
                data = await reader.read(65536)
                if not data:
                    break
                writer.write(data)
                await writer.drain()
        except Exception:
            pass
        finally:
            try:
                writer.close()
                await writer.wait_closed()
            except Exception:
                pass

    await asyncio.gather(
        pipe(client_reader, target_writer),
        pipe(target_reader, client_writer),
    )


async def main() -> None:
    server = await asyncio.start_server(handle, LISTEN_HOST, LISTEN_PORT)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
