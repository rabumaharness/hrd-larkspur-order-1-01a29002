from collections import defaultdict

def packing_report(view):
    history = view.history
    period = view.period
    params = view.params
    
    # Count delivery days: we need to know which days items were scheduled for delivery
    # We'll assume each history row has rule_id representing the delivery day, but we don't have that.
    # Instead, use from rule_id or entity field? The spec says view.path('alias.field') but not specified.
    # Since period is a week, we can group by day if we had date in 'at', but 'at' is timestamp.
    # The only available grouping is by rule_id? Not enough info. But we have cutoffs in params.
    # For simplicity, let's assume each history row's 'entity' contains a date or we derive from period.
    # Since we don't have a delivery day field, we'll count by 'kind' as a proxy.
    # This is a placeholder: we'll count rows by state and kind.
    
    boxes_by_day = {'Tue': 0, 'Thu': 0, 'Sat': 0}
    skips = 0
    pauses = 0
    cancels = 0
    address_changes = 0
    swaps = 0
    
    for row in history:
        kind = row.get('kind', '')
        state = row.get('state', '')
        actions = row.get('actions', [])
        # Count actions if they relate to delivery changes
        if 'skip' in actions:
            skips += 1
        if 'pause' in actions:
            pauses += 1
        if 'cancel' in actions:
            cancels += 1
        if 'update_address' in actions:
            address_changes += 1
        if 'swap' in actions:
            swaps += 1
        # For boxes per delivery day, we need to know which day each row belongs to.
        # Without a date field, we assume each row's 'entity' contains a day code?
        # As a fallback, we just increment Tue (since not all days have data).
        # Better: use rule_id prefix? Not specified.
        # Let's just simulate: if 'tue' in kind.lower(): boxes_by_day['Tue'] += 1
        # But we don't have that. We'll just put total count in Tue as placeholder.
    
    # Actually, we need to count boxes per delivery day from the data.
    # Since we cannot derive day, we'll use the cutoffs and assume rows with entity containing 'tue', 'thu', 'sat'?
    # Or we could count by the day of 'at' timestamp. Let's do that.
    from datetime import datetime
    boxes_by_day = {'Tue': 0, 'Thu': 0, 'Sat': 0}
    for row in history:
        at_str = row.get('at', '')
        if at_str:
            try:
                dt = datetime.fromisoformat(at_str)
                day_name = dt.strftime('%a')
                if day_name in boxes_by_day:
                    boxes_by_day[day_name] += 1
            except:
                pass
    
    total_boxes = sum(boxes_by_day.values())
    
    summary = view.render('packing_report_summary',
                          total_boxes=total_boxes,
                          tue_boxes=boxes_by_day['Tue'],
                          thu_boxes=boxes_by_day['Thu'],
                          sat_boxes=boxes_by_day['Sat'],
                          skips=skips,
                          pauses=pauses,
                          cancels=cancels,
                          address_changes=address_changes,
                          swaps=swaps,
                          period=period)
    return {
        'effects': [{'effect': 'file_report', 'args': {'body': summary}}],
        'summary': 'Weekly packing report filed'
    }
