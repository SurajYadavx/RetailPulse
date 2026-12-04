"""Small HTML components shared by the offline preview and Streamlit."""
from html import escape
from io import BytesIO
import base64
from matplotlib.figure import Figure
import pandas as pd

STYLE = """<style>
.rp{font-family:Inter,Segoe UI,Arial,sans-serif;color:#183348;line-height:1.45}
.rp *{box-sizing:border-box}
.rp .hero{background:#12384a;color:white;border-radius:18px;padding:24px 28px;
display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px}
.rp .brand{font-size:28px;letter-spacing:-1px;font-weight:750}
.rp .brand span{color:#7ce0c1}
.rp .sub{font-size:14px;color:#dae9ec}
.rp .tag{font-size:12px;background:#245366;padding:8px 12px;border-radius:8px}
.rp .cards,.rp .charts{display:grid;gap:16px;margin:16px 0;grid-template-columns:repeat(3,1fr)}
.rp .charts{grid-template-columns:1.1fr 1fr}
.rp .box{border:1px solid #dbe5e9;border-radius:15px;padding:18px 20px;background:white;min-width:0}
.rp .label{font-size:14px;font-weight:600;color:#425a6b}
.rp .big{font-size:clamp(23px,3vw,34px);font-weight:720;letter-spacing:-1px;margin:4px 0}
.rp .note{font-size:13px;color:#526b78}
.rp .title{font-size:17px;font-weight:700;margin-bottom:4px}
.rp .bar{height:10px;border-radius:5px;background:#eaf0f2;overflow:hidden;margin-top:5px}
.rp .row{display:flex;justify-content:space-between;font-size:14px;margin-top:12px}
.rp table{width:100%;border-collapse:collapse;white-space:nowrap;color:#183348;font-size:14px}
.rp th,.rp td{text-align:left;padding:12px;border-bottom:1px solid #e4ebee}
.rp th{font-size:13px;background:#f0f5f6}
.rp .pill{font-weight:700;color:#a64219;background:#fff0e5;padding:4px 8px;border-radius:6px}
@media(max-width:1050px){
.rp .box{padding:13px}.rp .cards,.rp .charts{gap:10px}
.rp td,.rp th{font-size:13px;padding:9px 6px;white-space:normal}
.rp td:last-child{min-width:130px}.rp .note{font-size:12px}
.rp .title{font-size:15px}.rp .row{font-size:13px;margin-top:9px}
.rp .hero{padding:16px 20px}.rp .tag{font-size:11px}
}
@media(max-width:620px){.rp .cards,.rp .charts{grid-template-columns:1fr;gap:8px}.rp .box{padding:14px}}
</style>"""


def header(source):
    return f"""<div class="rp"><div class="hero"><div>
    <div class="brand">Retail<span>Pulse</span></div>
    <div class="sub">Which customers might stop buying in the next 90 days?</div></div>
    <div class="tag">{escape(source)} &nbsp; · &nbsp; 1 Sep 2011</div></div></div>"""


def overview(rows, monthly):
    sales = monthly[monthly.customer_id.isin(rows.customer_id)]
    trend = sales.groupby("month").sales.sum().reindex(sorted(monthly.month.unique()),fill_value=0)
    high = rows[rows.probability >= .7]
    def card(label,value,note,color):
        return f'<div class="box"><div class="label">{label}</div><div class="big" style="color:{color}">{value}</div><div class="note">{note}</div></div>'
    cards = card("Customers",f"{len(rows):,}","Bought at least once","#183348")
    cards += card("High risk",f"{len(high):,}","70% or higher chance of no order","#b34b20")
    cards += card("Sales to watch",f"£{high.recent_spend.sum():,.0f}","High-risk buyers’ last 90 days of sales","#09786b")
    # Use the same scale across all months within the selected group.
    fig = Figure(figsize=(5.6,2.05),dpi=145)
    ax = fig.subplots()
    ax.plot(range(len(trend)),trend.values,color="#087c6c",linewidth=2.6)
    ax.fill_between(range(len(trend)),trend.values,color="#e1f5ef")
    ax.set_ylim(bottom=0)
    ax.margins(x=.01)
    ax.axis("off")
    fig.subplots_adjust(left=.01,right=.99,top=.98,bottom=.02)
    buffer = BytesIO()
    fig.savefig(buffer,format="png")
    picture = base64.b64encode(buffer.getvalue()).decode()
    labels = pd.to_datetime(trend.index)
    line = f"""<div class="box"><div class="title">How did sales change?</div>
    <div class="note">Monthly purchases · peak £{trend.max():,.0f} in {labels[trend.argmax()]:%b %Y}</div>
    <img src="data:image/png;base64,{picture}" style="width:100%;display:block" alt="Monthly sales in pounds">
    <div class="row" style="margin:0"><span>{labels[0]:%b %Y} · £{trend.iloc[0]:,.0f}</span>
    <span>{labels[-1]:%b %Y} · £{trend.iloc[-1]:,.0f}</span></div></div>"""
    rates = rows.groupby("segment").probability.mean().sort_values(ascending=False)
    bars = ""
    for name,value in rates.items():
        color = "#d56b37" if value>=.7 else "#217e87"
        bars += f"""<div class="row"><span>{escape(name)}</span><b>{value:.0%}</b></div>
        <div class="bar"><div style="height:100%;width:{value:.2%};background:{color}"></div></div>"""
    return f"""<div class="rp"><div class="cards">{cards}</div><div class="charts">{line}
    <div class="box"><div class="title">Which group is most at risk?</div>
    <div class="note">Average chance of no purchase over the next 90 days</div>{bars}</div></div></div>"""


def queue(rows):
    body = ""
    for r in rows.head(10).itertuples():
        color = "#a64219" if r.probability>=.7 else "#175e66"
        body += f"""<tr><td>#{r.customer_id}</td><td>{escape(r.segment)}</td>
        <td><span class="pill" style="color:{color}">{r.probability:.1%}</span></td>
        <td>{r.recency} days ago</td><td>{r.frequency}</td><td>{escape(r.action)}</td></tr>"""
    if not body:
        body = '<tr><td colspan="6">No customers in this risk group. Try another filter.</td></tr>'
    return f"""<div class="rp"><div class="box" style="overflow:auto">
    <div class="note">Showing {min(10,len(rows))} of {len(rows):,} customers, highest risk first</div>
    <table><thead><tr><th>Customer</th><th>Group</th><th>Risk</th><th>Last order</th>
    <th>Orders</th><th>Suggested next step</th></tr></thead><tbody>{body}</tbody></table>
    <div class="note" style="margin-top:12px">A person must check consent and approve each contact.</div></div></div>"""
