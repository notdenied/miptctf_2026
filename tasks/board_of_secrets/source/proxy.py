import aiohttp

from aiohttp import web


UPSTREAM = "http://127.0.0.1:80"  # nginx
LISTEN_PORT = 8080


async def proxy_handler(request: web.Request) -> web.StreamResponse:
    upstream_url = f"{UPSTREAM}{request.path_qs}"

    headers = dict(request.headers)
    headers.pop("Host", None)

    body = await request.read()

    async with aiohttp.ClientSession() as session:
        method = request.method
        async with session.request(
            method,
            upstream_url,
            headers=headers,
            data=body,
            allow_redirects=False,
        ) as upstream_resp:
            resp_headers = dict(upstream_resp.headers)

            for h in ("Transfer-Encoding", "Content-Encoding", "Connection"):
                resp_headers.pop(h, None)

            resp_body = await upstream_resp.read()
            client_ip = request.remote

            # If the response carries x-secret-response and the client
            # is NOT localhost, strip the body.
            has_secret = False
            for hdr_name, hdr_value in upstream_resp.headers.items():
                if "x-secret-response" in hdr_name.lower():
                    has_secret = True
                    break

            if has_secret and client_ip != "127.0.0.1":
                print('[proxy] Censored body:', resp_body)
                resp_body = b""
                resp_headers["Content-Length"] = "0"

            response = web.Response(
                status=upstream_resp.status,
                headers=resp_headers,
                body=resp_body,
            )
            return response


app = web.Application()
app.router.add_route("*", "/{path_info:.*}", proxy_handler)

if __name__ == "__main__":
    print(f"[proxy] Listening on 0.0.0.0:{LISTEN_PORT}, upstream={UPSTREAM}")
    web.run_app(app, host="0.0.0.0", port=LISTEN_PORT)
