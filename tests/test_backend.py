from copy import deepcopy
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen
import json

import pytest

from jobfeed.api import make_handler
from jobfeed.feed import dedupe, fresher_feed, load, min_years, search


def job(identifier, city='Pune', experience='0-2 yrs', date='2026-11-01'):
    return dict(id=identifier, company='Acme', title='Data Analyst', city=city,
                experience=experience, posted_on=date, url='https://example.com/' + identifier)


def test_search_filters_sorts_and_does_not_mutate():
    jobs = [job('a', ' Bangalore '), job('b', 'PUNE', date='2026-11-03'),
            dict(job('c', 'Mumbai'), title='Engineer'), job('d', 'Remote', '5+ years')]
    original = deepcopy(jobs)
    assert [j['id'] for j in search(jobs)] == ['b', 'a', 'c']
    assert search(jobs, 'bengaluru', ' ANALYST ')[0]['city'] == 'Bengaluru'
    assert len(search(jobs, fresher_only=False)) == 4
    assert len(search(jobs, ' ', ' ')) == 3
    assert search(jobs, 'Chennai') == []
    assert jobs == original
    assert fresher_feed(jobs) == search(jobs)


def test_dedupe_aliases_and_first_record_policy():
    first = job('a', 'Bangalore', '5+ years')
    second = dict(job('b', 'Bengaluru'), company=' ACME ', title='DATA ANALYST')
    assert dedupe([first, second]) == [first]
    assert search([first, second]) == []
    assert search([first, second], fresher_only=False)[0]['id'] == 'a'


def test_experience_and_empty_inputs():
    assert min_years('3 to 1 years') == 1
    assert min_years('Internship') == 0
    assert min_years('Not specified') is None
    assert search([]) == []
    assert len(load()) == 325


def test_http_endpoint():
    server = ThreadingHTTPServer(('127.0.0.1', 0), make_handler([job('a'), job('b', 'Remote', '5+ years')]))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f'http://127.0.0.1:{server.server_port}'
    try:
        with urlopen(base + '/jobs?city=pune&q=ANALYST') as response:
            assert response.status == 200
            assert response.headers.get_content_type() == 'application/json'
            assert [j['id'] for j in json.load(response)] == ['a']
        with urlopen(base + '/jobs?fresher_only=false') as response:
            assert len(json.load(response)) == 2
        with urlopen(base + '/cities') as response:
            assert json.load(response) == ['Pune']
        for path, content_type in [('/', 'text/html'), ('/styles.css', 'text/css'), ('/app.js', 'text/javascript')]:
            with urlopen(base + path) as response:
                assert response.status == 200
                assert response.headers.get_content_type() == content_type
                assert response.read()
        for path, status in [('/missing', 404), ('/jobs?fresher_only=invalid', 400)]:
            with pytest.raises(HTTPError) as error:
                urlopen(base + path)
            assert error.value.code == status
            assert 'error' in json.load(error.value)
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
