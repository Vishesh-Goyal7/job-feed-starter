"""Exercise the actual deployment entrypoints over HTTP."""
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen
import json
import runpy

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize('endpoint', ['jobs', 'cities'])
def test_vercel_entrypoint(endpoint, monkeypatch, tmp_path):
    # Loading must work without the repository as the current directory.
    monkeypatch.chdir(tmp_path)
    handler = runpy.run_path(str(ROOT / 'api' / f'{endpoint}.py'))['handler']
    server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f'http://127.0.0.1:{server.server_port}'
    try:
        values = []
        for path in [f'/{endpoint}', f'/api/{endpoint}']:
            with urlopen(base + path + '?city=Pune&q=analyst') as response:
                assert response.status == 200
                values.append(json.load(response))
        assert values[0] == values[1]
        assert values[0]
        if endpoint == 'jobs':
            assert all(j['city'] == 'Pune' and 'analyst' in j['title'].lower() for j in values[0])
            dates = [j['posted_on'] for j in values[0]]
            assert dates == sorted(dates, reverse=True)
            with pytest.raises(HTTPError) as error:
                urlopen(base + '/api/jobs?fresher_only=wrong')
            assert error.value.code == 400
        else:
            assert 'Pune' in values[0]
            assert values[0] == sorted(set(values[0]))
        # Vercel's function must not serve frontend/source files.
        for path in ['/', '/app.js', '/data/jobs.json', '/jobfeed/feed.py']:
            with pytest.raises(HTTPError) as error:
                urlopen(base + path)
            assert error.value.code == 404
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
