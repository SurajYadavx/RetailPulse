from . import CUT, END


def outcomes(lines, ids):
    future = lines[(lines.date >= CUT) & (lines.date < END) & ~lines.returned]
    spend = future.groupby("customer_id").amount.sum().reindex(ids, fill_value=0)
    return spend.eq(0).astype(int), spend
