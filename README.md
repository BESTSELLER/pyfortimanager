# pyfortimanager

A Python client for Fortinet's
[FortiManager](https://www.fortinet.com/products/management/fortimanager) JSON-RPC API.

> **Compatibility:** This client targets FortiManager 7.6.x. Its endpoint methods
> originated in integrations with earlier FortiManager releases, and individual
> endpoint and parameter combinations have not all been tested against a 7.6.9
> appliance. Test configuration-changing operations in a lab before using them
> in production.

The client does not cover every FortiManager endpoint. Use `custom_request()` for
endpoints without a dedicated method. Contributions for missing endpoints are
welcome.

## Requirements

- Python 3.14 or newer
- FortiManager with a REST API administrator and API key

## Install

```shell
python -m pip install pyfortimanager
```

`requests` is installed as a package dependency. You do not need `uv` to use the
library.

## Quick start

```python
from pyfortimanager import Api

with Api(
    host="https://fortimanager.example.com",
    token="<api-key>",
) as fmg:
    devices = fmg.fortigates.all()
    for device in devices["data"]:
        print(device["name"])
```

The client uses bearer-token authentication, verifies TLS certificates by
default, and applies a 30-second HTTP timeout. The `pyfortimanager.api` alias is
still available for compatibility; new code can use `pyfortimanager.Api`.

## Connection options

Set a longer timeout or configure retries, certificate verification, proxies,
or request headers when creating the client:

```python
from pyfortimanager import Api

with Api(
    host="https://fortimanager.example.com",
    token="<api-key>",
    timeout=(5, 45),
    retries=3,
    verify="/path/to/ca-bundle.pem",
    proxies={"https": "http://proxy.example.com:8080"},
    headers={"X-Request-Source": "automation"},
) as fmg:
    status = fmg.system.status()
```

Retries apply only to JSON-RPC `get` operations. The client closes its own HTTP
session when the context exits. A session passed through the `session` argument
remains caller-owned. Avoid `verify=False` unless you understand and accept the
TLS security risk.

HTTP transport timeouts and managed-device proxy timeouts are separate. If a
proxy operation may run for its full `proxy_timeout`, set the HTTP read timeout
longer than that value.

## Responses and errors

Run the examples below inside the `with Api(...) as fmg:` block shown in Quick
start so the client remains open.

Resource methods return FortiManager response objects, including their
operation-level `status`. A status code of `0` indicates success:

```python
result = fmg.fortigates.all()
if result["status"]["code"] == 0:
    print(result["data"])
else:
    print(result["status"]["message"])
```

Transport and API failures raise specific exceptions:

- `FortiManagerConnectionError` for connection failures
- `FortiManagerHTTPError` for unsuccessful HTTP responses
- `FortiManagerProtocolError` for invalid JSON-RPC responses
- `FortiManagerAPIError` for JSON-RPC envelope errors

## Examples

### Make a custom API request

Use `custom_request()` to call an endpoint that does not have a dedicated
resource method:

```python
import json

result = fmg.system.custom_request(
    params={
        "url": "/dvmdb/adom/root/device",
        "option": ["get meta"],
    },
    method="get",
)
print(json.dumps(result, indent=2))
```

### Add a FortiGate

This example adds a model device to Device Manager with the minimum required
fields:

```python
result = fmg.fortigates.add(
    serial="FGT60FTK1234ABCD",
    mr=0,
    os_ver=7,
)
print(result["status"])
```

### Get Wi-Fi clients through a FortiGate

Proxy calls make a FortiOS API request through FortiManager. The FortiGate must
be online. The response includes a FortiManager status and a FortiGate API
response:

```python
result = fmg.fortiaps_proxy.clients(fortigate="FortiGate-VM64-1")
print(result)
```

## Network Central compatibility

The client supports Network Central workflows for ADOM-aware AP and switch
firmware upgrades, switch lookup by hardware serial, IPsec configuration and
status, and managed-switch status. Before a switch write, it resolves the
current switch name by serial; ambiguous identities return an unsuccessful
operation result.

When migrating from Network Central's embedded client, note these differences:

- `fortigates.all()` is scoped to the client's ADOM. Use
  `fortigates.all(all_adoms=True)` to query the global device database. If no
  ADOM is selected, request the global scope explicitly.
- For FortiGate creation, the standalone client puts `prefer_img_ver` at the
  request-data level; the embedded client puts it inside `device`. Verify the
  behavior you need on the appliance before switching.
- The embedded client's exception class is distinct. Import response helpers
  and `FortiManagerError` from this package when migrating.

## Development

This repository uses `uv` for dependency resolution, development, and builds:

```shell
uv sync --group dev
uv run ruff check .
uv run python -m unittest discover -s tests
uv build
```

## Publishing

GitHub releases are published to PyPI by
[`.github/workflows/publish.yml`](.github/workflows/publish.yml). Before the
first release, configure a PyPI Trusted Publisher with:

- Owner: `BESTSELLER`
- Repository: `pyfortimanager`
- Workflow: `publish.yml`
- Environment: `pypi`

The workflow uses OIDC, so no PyPI API token is needed. The release tag must
match `v` followed by the package version (for example, `v4.0.0`).

## Further reading

- [FortiManager 7.6 API best practices: Getting started](https://docs.fortinet.com/document/fortimanager/7.6.0/api-best-practices/140185/getting-started)
- [FortiManager 7.6 API best practices](https://docs.fortinet.com/document/fortimanager/7.6.0/api-best-practices/889159/best-practices)
- [FortiManager 7.6.9 release notes](https://docs.fortinet.com/document/fortimanager/7.6.9/release-notes/723553)
