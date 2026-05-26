import asyncio
import logging
import math
import re
from copy import copy
from typing import List, NamedTuple

try:
    from pytest_asyncio import fixture as asyncio_fixture
except ImportError:
    # Backward compatability for pytest-asyncio<0.17
    import pytest

    asyncio_fixture = pytest.fixture

from aiohttp import web, ClientSession
from aiohttp.client_reqrep import ClientRequest
from aiohttp.connector import TCPConnector
from aiohttp.helpers import sentinel
from aiohttp.test_utils import BaseTestServer
from aiohttp.web_request import BaseRequest
from aiohttp.web_response import StreamResponse, json_response
from aiohttp.web_runner import ServerRunner
from aiohttp.web_server import Server

from aresponses.errors import (
    NoRouteFoundError,
    UnusedRouteError,
    UnorderedRouteCallError,
)
from aresponses.utils import _text_matches_pattern, ANY

logger = logging.getLogger(__name__)


class RawResponse(StreamResponse):
    """
    Allow complete control over the response

    Useful for mocking invalid responses
    """

    def __init__(self, body):
        super().__init__()
        self._body = body

    async def _start(self, request, *_, **__):
        pass

    async def write_eof(self, *_, **__):  # noqa
        pass


class Route:
    def __init__(
        self,
        method_pattern=ANY,
        host_pattern=ANY,
        path_pattern=ANY,
        body_pattern=ANY,
        match_querystring=False,
        repeat=1,
    ):
        self.method_pattern = method_pattern
        self.host_pattern = host_pattern
        self.path_pattern = path_pattern
        self.body_pattern = body_pattern
        self.match_querystring = match_querystring
        self.repeat = repeat

    async def matches(self, request):
        pass

    def __str__(self):
        return (
            f"method={self.method_pattern} host_pattern={self.host_pattern} "
            f"path={self.path_pattern} body={self.body_pattern} "
            f"match_querystring={self.match_querystring}"
        )

    def __repr__(self):
        return (
            f"Route(method={repr(self.method_pattern)}, "
            f"host_pattern={repr(self.host_pattern)}, "
            f"path={repr(self.path_pattern)}, "
            f"body={repr(self.body_pattern)}, "
            f"match_querystring={repr(self.match_querystring)})"
        )


class RoutingLog(NamedTuple):
    request: BaseRequest
    route: Route
    response: StreamResponse


class ResponsesMockServer(BaseTestServer):
    ANY = ANY
    Response = web.Response
    RawResponse = RawResponse
    INFINITY = math.inf
    LOCALHOST = re.compile(r"127\.0\.0\.1:?\d{0,5}")

    def __init__(self, *, scheme=sentinel, host="127.0.0.1", **kwargs):
        self._responses = []
        self._exception = None
        self._unmatched_requests = []
        self._first_unordered_route = None
        self._request_count = 0
        self._history = []
        super().__init__(scheme=scheme, host=host, **kwargs)

    async def _make_runner(self, debug=True, **kwargs):
        pass

    async def _handler(self, request):
        pass

    def add(
        self,
        host_pattern=ANY,
        path_pattern=ANY,
        method_pattern=ANY,
        response="",
        *,
        route=None,
        body_pattern=ANY,
        match_querystring=False,
        repeat=1,
    ):
        """
        Adds a route and response to the mock server.

        When the route is hit `repeat` times it will be removed from the routing table.Z

        :param host_pattern:
        :param path_pattern:
        :param method_pattern:
        :param response:
        :param route: A Route object.  Overrides all args except for `response`.
                        Useful for custom matching.
        :param body_pattern:
        :param match_querystring:
        :param repeat:
        :return:
        """
        pass

    def add_local_passthrough(self, repeat=INFINITY):
        pass

    async def _find_response(self, request):
        pass

    async def _prepare_response(self, request, response):
        """Prepare response, depends on type."""
        pass

    async def passthrough(self, request):
        """Make non-mocked network request"""
        pass

    async def __aenter__(self) -> "ResponsesMockServer":
        await self.start_server(loop=self._loop)

        self._old_resolver_mock = TCPConnector._resolve_host

        async def _resolver_mock(_self, host, port, traces=None):
            pass

        TCPConnector._resolve_host = _resolver_mock

        self._old_is_ssl = ClientRequest.is_ssl
        ClientRequest._aresponses_direct_is_ssl = ClientRequest.is_ssl

        def new_is_ssl(_self):
            pass

        ClientRequest.is_ssl = new_is_ssl

        # store whether a request was an SSL request in the `AResponsesIsSSL` header
        self._old_init = ClientRequest.__init__

        def new_init(_self, *largs, **kwargs):
            pass

        ClientRequest.__init__ = new_init

        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        TCPConnector._resolve_host = self._old_resolver_mock
        ClientRequest.is_ssl = self._old_is_ssl
        ClientRequest.__init__ = self._old_init

        await self.close()

    def assert_no_unused_routes(self, ignore_infinite_repeats=False):
        pass

    def assert_called_in_order(self):
        pass

    def assert_all_requests_matched(self):
        pass

    def assert_plan_strictly_followed(self):
        pass

    @property
    def history(self) -> List[RoutingLog]:
        pass


@asyncio_fixture()
async def aresponses() -> ResponsesMockServer:
    loop = asyncio.get_running_loop()
    async with ResponsesMockServer(loop=loop) as server:
        yield server
