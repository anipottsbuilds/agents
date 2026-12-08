#!/usr/bin/env python3
"""Rename through Codex's native API when the app MCP is unavailable."""
import argparse
import json
import queue
import shutil
import subprocess
import threading


def rename(thread_id, title):
    executable = shutil.which('codex')
    if not executable:
        raise RuntimeError('codex is not on PATH')
    process = subprocess.Popen([executable, 'app-server', '--stdio'], stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
    replies = queue.Queue()
    def read():
        for line in process.stdout:
            try:
                replies.put(json.loads(line))
            except ValueError:
                pass
        replies.put({'error': {'message': 'app server closed'}})
    threading.Thread(target=read, daemon=True).start()
    errors = []
    def read_errors():
        for line in process.stderr:
            errors.append(line.strip())
            del errors[:-5]
    threading.Thread(target=read_errors, daemon=True).start()
    counter = 0
    def request(method, params):
        nonlocal counter
        counter += 1
        process.stdin.write(json.dumps({'id': counter, 'method': method, 'params': params})+'\n')
        process.stdin.flush()
        import time
        deadline = time.monotonic()+20
        while True:
            try:
                reply = replies.get(timeout=max(.01, deadline-time.monotonic()))
            except queue.Empty:
                raise TimeoutError('native API timed out; diagnostics: ' + '; '.join(errors)) from None
            if reply.get('error') and 'id' not in reply:
                raise RuntimeError('native app server is unavailable')
            if reply.get('id') == counter:
                if 'error' in reply:
                    raise RuntimeError(reply['error'].get('message', 'native API failed'))
                return reply['result']
            if time.monotonic() >= deadline:
                raise TimeoutError('native API timed out')
    try:
        request('initialize', {'clientInfo': {'name': 'thread_naming', 'version': '1.0'}})
        process.stdin.write('{"method":"initialized"}\n')
        process.stdin.flush()
        current = request('thread/read', {'threadId': thread_id, 'includeTurns': False})['thread']
        cursor = None
        while True:
            params = {'cwd': current['cwd'], 'limit': 100}
            if cursor:
                params['cursor'] = cursor
            page = request('thread/list', params)
            if any(t.get('name') == title and t['id'] != thread_id for t in page['data']):
                raise RuntimeError('same-project title collision; left unchanged')
            cursor = page.get('nextCursor')
            if not cursor:
                break
        request('thread/name/set', {'threadId': thread_id, 'name': title})
        actual = request('thread/read', {'threadId': thread_id, 'includeTurns': False})['thread']
        if actual.get('name') != title:
            raise RuntimeError('native title readback did not match')
        return {'thread_id': thread_id, 'title': actual['name'], 'verified': True}
    finally:
        process.terminate()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('thread_id')
    parser.add_argument('title')
    args = parser.parse_args()
    print(json.dumps(rename(args.thread_id, args.title)))
