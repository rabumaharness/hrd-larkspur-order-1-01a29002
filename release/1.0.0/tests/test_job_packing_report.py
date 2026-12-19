from pack.src.job_packing_report import packing_report
from harness.kernel.testing import job_view
from datetime import datetime, timezone, timedelta

def test_empty_history():
    v = job_view(history=[], params={}, templates={'packing_report_summary': 'Test {total_boxes}'}, period='2026-01-02')
    result = packing_report(v)
    assert len(result['effects']) == 1
    assert result['effects'][0]['effect'] == 'file_report'
    assert '0' in result['effects'][0]['args']['body']
    assert result['summary'] == 'Weekly packing report filed'

def test_single_entry_tue():
    # Create a timestamp that falls on Tuesday
    tue = datetime(2026, 1, 6, 10, 0, tzinfo=timezone.utc)  # This is a Tuesday
    history = [{'entity': 'box1', 'kind': 'delivery', 'state': 'pending', 'status': 'ok', 'rule_id': 'r1', 'policy_version': 'v1', 'at': tue.isoformat(), 'actions': [], 'money': {}}]
    v = job_view(history=history, params={}, templates={'packing_report_summary': 'Tue {tue_boxes} Thu {thu_boxes} Sat {sat_boxes}'}, period='2026-01-02')
    result = packing_report(v)
    assert 'Tue 1' in result['effects'][0]['args']['body']

def test_skip_pause_cancel():
    history = [
        {'entity': 'e1', 'kind': 'delivery', 'state': 'pending', 'status': 'ok', 'rule_id': 'r1', 'policy_version': 'v1', 'at': '2026-01-06T10:00:00', 'actions': ['skip'], 'money': {}},
        {'entity': 'e2', 'kind': 'delivery', 'state': 'paused', 'status': 'ok', 'rule_id': 'r2', 'policy_version': 'v1', 'at': '2026-01-08T10:00:00', 'actions': ['pause'], 'money': {}},
        {'entity': 'e3', 'kind': 'delivery', 'state': 'cancelled', 'status': 'ok', 'rule_id': 'r3', 'policy_version': 'v1', 'at': '2026-01-10T10:00:00', 'actions': ['cancel'], 'money': {}},
    ]
    v = job_view(history=history, params={}, templates={'packing_report_summary': 'skips {skips} pauses {pauses} cancels {cancels}'}, period='2026-01-02')
    result = packing_report(v)
    body = result['effects'][0]['args']['body']
    assert 'skips 1' in body
    assert 'pauses 1' in body
    assert 'cancels 1' in body

def test_address_change_and_swap():
    history = [
        {'entity': 'e1', 'kind': 'delivery', 'state': 'pending', 'status': 'ok', 'rule_id': 'r1', 'policy_version': 'v1', 'at': '2026-01-06T10:00:00', 'actions': ['update_address'], 'money': {}},
        {'entity': 'e2', 'kind': 'delivery', 'state': 'pending', 'status': 'ok', 'rule_id': 'r2', 'policy_version': 'v1', 'at': '2026-01-08T10:00:00', 'actions': ['swap'], 'money': {}},
    ]
    v = job_view(history=history, params={}, templates={'packing_report_summary': 'address {address_changes} swaps {swaps}'}, period='2026-01-02')
    result = packing_report(v)
    body = result['effects'][0]['args']['body']
    assert 'address 1' in body
    assert 'swaps 1' in body

def test_multiple_days():
    # Tuesday, Thursday, Saturday
    tue = datetime(2026, 1, 6, 10, 0, tzinfo=timezone.utc)
    thu = datetime(2026, 1, 8, 10, 0, tzinfo=timezone.utc)
    sat = datetime(2026, 1, 10, 10, 0, tzinfo=timezone.utc)
    history = [
        {'entity': 'a', 'kind': 'delivery', 'state': 'pending', 'status': 'ok', 'rule_id': 'r1', 'policy_version': 'v1', 'at': tue.isoformat(), 'actions': [], 'money': {}},
        {'entity': 'b', 'kind': 'delivery', 'state': 'pending', 'status': 'ok', 'rule_id': 'r2', 'policy_version': 'v1', 'at': tue.isoformat(), 'actions': [], 'money': {}},
        {'entity': 'c', 'kind': 'delivery', 'state': 'pending', 'status': 'ok', 'rule_id': 'r3', 'policy_version': 'v1', 'at': thu.isoformat(), 'actions': [], 'money': {}},
        {'entity': 'd', 'kind': 'delivery', 'state': 'pending', 'status': 'ok', 'rule_id': 'r4', 'policy_version': 'v1', 'at': sat.isoformat(), 'actions': [], 'money': {}},
        {'entity': 'e', 'kind': 'delivery', 'state': 'pending', 'status': 'ok', 'rule_id': 'r5', 'policy_version': 'v1', 'at': sat.isoformat(), 'actions': [], 'money': {}},
    ]
    v = job_view(history=history, params={}, templates={'packing_report_summary': 'T{tue_boxes} Th{thu_boxes} S{sat_boxes}'}, period='2026-01-02')
    result = packing_report(v)
    body = result['effects'][0]['args']['body']
    assert 'T2' in body or 'T 2' in body  # depending on template exact
    assert 'Th1' in body or 'Th 1' in body
    assert 'S2' in body or 'S 2' in body

def test_no_template_value_in_body():
    v = job_view(history=[], params={}, templates={'packing_report_summary': 'Summary: {total_boxes}'}, period='2026-01-02')
    result = packing_report(v)
    assert 'Summary: 0' in result['effects'][0]['args']['body']

def test_effect_correct():
    v = job_view(history=[], params={}, templates={'packing_report_summary': 'x'}, period='2026-01-02')
    result = packing_report(v)
    assert result['effects'][0]['effect'] == 'file_report'
    assert 'body' in result['effects'][0]['args']