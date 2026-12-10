import json
import runpy
import sqlite3
from subprocess import TimeoutExpired
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

parts = runpy.run_path(str(Path(__file__).with_name('native-probe.py')))
server = parts['ThreadingHTTPServer'](('127.0.0.1', 0), parts['Endpoint'])
Thread(target=server.serve_forever, daemon=True).start()
native = parts['Native'](server)

def apply(db_file, kind, subject, fail=False):
    with sqlite3.connect(db_file) as db:
        db.execute('PRAGMA synchronous=FULL')
        db.execute('CREATE TABLE IF NOT EXISTS gate (kind TEXT PRIMARY KEY, subject TEXT NOT NULL)')
        if kind == 'decision' and db.execute("SELECT subject FROM gate WHERE kind='request'").fetchone() != (subject,):
            raise ValueError('unmatched scoped request')
        db.execute('INSERT INTO gate VALUES (?,?) ON CONFLICT DO NOTHING', (kind,subject))
        if db.execute('SELECT subject FROM gate WHERE kind=?',(kind,)).fetchone() != (subject,):
            raise ValueError('conflicting replay')
        if fail:
            raise OSError('injected failed commit')
    with sqlite3.connect(db_file) as observer:
        assert observer.execute('SELECT subject FROM gate WHERE kind=?',(kind,)).fetchone()==(subject,)

try:
    thread=native.start()
    turn=native.turn(thread,'PROBE_TOOL_INPUT')
    q=native.wait('item/tool/requestUserInput',turn)
    scoped=f'fixture-story:assignment-A:{thread}:{turn}:{q["id"]}'
    with TemporaryDirectory() as directory:
        database=Path(directory)/'scope.db'
        forwarded=[]
        def gate(kind, subject, forward, fail=False):
            apply(database,kind,subject,fail)
            forward()
        def try_fault(kind,subject,forward):
            try:
                gate(kind,subject,forward,True)
            except OSError as exc:
                assert str(exc)=='injected failed commit'
            else:
                raise AssertionError('fault not raised')
        show=lambda:forwarded.append('request')
        response={'id':q['id'],'result':{'answers':{'approval1144':{'answers':['Proceed (Recommended)']}}}}
        def resume():
            forwarded.append('resume')
            native.push(response)
        try_fault('request',scoped,show)
        assert not forwarded
        gate('request',scoped,show)
        try_fault('decision',scoped,resume)
        assert forwarded==['request']
        try:
            gate('decision','fixture-story:assignment-B:wrong-request',resume)
        except ValueError as exc:
            assert str(exc)=='unmatched scoped request'
        else:
            raise AssertionError('wrong scope accepted')
        gate('decision',scoped,resume)
        native.wait('turn/completed',turn)
        apply(database,'decision',scoped)
        with sqlite3.connect(database) as db:
            assert db.execute('SELECT COUNT(*) FROM gate').fetchone()==(2,)
        assert forwarded==['request','resume']
finally:
    native.process.stdin.close()
    try:
        native.close()
    except TimeoutExpired:
        native.process.kill()
        native.process.wait(timeout=5)
    server.shutdown()
    server.server_close()
print(json.dumps({'native':'real isolated Codex app-server, scripted localhost provider','faulted_notification':'suppressed','faulted_resume':'suppressed','foreign_assignment':'refused','durable_rows_after_replay':2,'native_completion_after_exact_reply':True},indent=2))
