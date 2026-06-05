"""Tab 5 — Custom Rep Support Card: topic/message/perception/LTIP gaps → future intent."""
import streamlit as st, pandas as pd, numpy as np
import plotly.graph_objects as go
from _shared import (TEAL,NAVY,CRIMSON,AMBER,GREEN,PURPLE,BLUE,LGRAY,MGRAY,DGRAY,DIM_META)

def render(eng, hcps, filter_bar=None):
    if hcps is None or hcps.empty: st.warning("No data loaded."); return
    df = filter_bar(hcps, "env") if filter_bar else hcps
    if df.empty: st.info("No HCPs match selected filters."); return

    st.markdown(f"""
<div style="margin-bottom:20px">
  <div style="font-size:9px;text-transform:uppercase;letter-spacing:.22em;color:{DGRAY};font-weight:600">REP SUPPORT CARD</div>
  <h1 style="font-family:'DM Serif Display',serif;font-size:38px;font-weight:300;color:#0F172A;line-height:1.1;margin-bottom:8px">
    Custom next-call playbook.</h1>
  <p style="font-size:12px;color:#475569;max-width:700px;line-height:1.65">
    Filter by specialty and practice setting. Each card shows: topic gaps, message gaps,
    perception gaps, LTIP/DSE gaps — and exactly what to do in the next visit.
    Only shows what can be derived from uploaded ATU + PET data.
  </p>
</div>""", unsafe_allow_html=True)

    # ── Filters ────────────────────────────────────────────────────────────
    fc1,fc2 = st.columns(2)
    with fc1:
        specs = ["All"] + sorted(df['specialty'].dropna().unique().tolist())
        sel_spec = st.selectbox("Specialty", specs)
    with fc2:
        setts = ["All"] + sorted(df['setting'].dropna().unique().tolist())
        sel_sett = st.selectbox("Practice Setting", setts)

    filtered = df.copy()
    if sel_spec != "All": filtered = filtered[filtered['specialty']==sel_spec]
    if sel_sett != "All": filtered = filtered[filtered['setting']==sel_sett]

    if filtered.empty:
        st.info("No HCPs match the selected filters."); return

    n_f = len(filtered)
    st.markdown(f'<div style="font-size:11px;color:{DGRAY};margin-bottom:16px">n={n_f} HCPs match filters</div>', unsafe_allow_html=True)

    # ── Summary panel for filtered group ──────────────────────────────────
    avg_ici = round(filtered['ICI'].mean(),1)
    n_ltip  = int(filtered['ltip_top2'].sum()) if 'ltip_top2' in filtered.columns else 0
    n_vora  = int((filtered['curr_vora']>0).sum()) if 'curr_vora' in filtered.columns else 0
    n_va    = int(filtered['any_va'].sum()) if 'any_va' in filtered.columns else 0

    mc = st.columns(4)
    for col,(lbl,val,sub,clr) in zip(mc,[
        ("AVG ICI",f"{avg_ici}","/ 100",TEAL),
        ("HAS VORA PATIENTS",f"{round(n_vora/n_f*100)}%",f"n={n_vora}",GREEN),
        ("LTIP TOP-2",f"{round(n_ltip/n_f*100)}%",f"n={n_ltip}",PURPLE),
        ("VA SHOWN IN VISIT",f"{round(n_va/n_f*100)}%",f"n={n_va}",AMBER),
    ]):
        with col:
            st.markdown(f"""
<div style="background:white;border:1px solid {MGRAY};border-radius:10px;padding:12px;text-align:center">
  <div style="font-size:8px;text-transform:uppercase;letter-spacing:.16em;color:{DGRAY};font-weight:600">{lbl}</div>
  <div style="font-size:28px;font-weight:700;color:{clr};font-family:'DM Serif Display',serif;line-height:1.1">{val}</div>
  <div style="font-size:9px;color:#94A3B8">{sub}</div>
</div>""", unsafe_allow_html=True)

    st.markdown("<br>",unsafe_allow_html=True)

    # ── Identify and display gaps ──────────────────────────────────────────
    def _gap(title, headline, body, evidence, color, how):
        st.markdown(f"""
<div style="background:white;border:1px solid {MGRAY};border-radius:12px;padding:16px 18px;margin-bottom:12px">
  <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:10px">
    <div style="flex:2">
      <div style="font-size:9px;text-transform:uppercase;letter-spacing:.18em;color:{color};font-weight:700;margin-bottom:4px">{title}</div>
      <div style="font-size:14px;font-weight:600;color:#0F172A;margin-bottom:6px">{headline}</div>
      <div style="font-size:11px;color:#334155;line-height:1.65">{body}</div>
    </div>
    <div style="flex:1;background:{LGRAY};border-radius:8px;padding:10px 12px">
      <div style="font-size:9px;text-transform:uppercase;color:{DGRAY};font-weight:600;margin-bottom:4px">DATA EVIDENCE</div>
      <div style="font-size:10px;color:#475569;line-height:1.55">{evidence}</div>
      <div style="font-size:9px;color:{DGRAY};margin-top:6px;font-style:italic">{how}</div>
    </div>
  </div>
</div>""", unsafe_allow_html=True)

    st.markdown(f'<div style="font-family:\'DM Serif Display\',serif;font-size:20px;color:#0F172A;margin-bottom:10px">Rep support blurbs — {sel_spec} · {sel_sett}</div>', unsafe_allow_html=True)

    # 1. LTIP gap
    ltip_avg = round(filtered['ltip_raw'].mean(),1) if 'ltip_raw' in filtered.columns else 0
    ltip_top2_pct = round(n_ltip/n_f*100)
    if ltip_avg < 6:
        _gap("LTIP GAP · PET C3_35Z",
             f"Post-visit intent is {ltip_avg}/7 — below top-2 box threshold",
             f"{ltip_top2_pct}% of {sel_spec} {sel_sett} HCPs are at LTIP top-2 (≥6). "
             f"The average LTIP delta (post−pre visit lift) is {round(filtered['ltip_delta'].mean(),1) if 'ltip_delta' in filtered.columns else '—'}. "
             "Close with a specific commitment: 'Based on what we discussed today, will you consider the IDH inhibitor for your next eligible GTR patient?'",
             f"PET C3_35Z avg {ltip_avg}/7 · LTIP delta avg {round(filtered['ltip_delta'].mean(),1) if 'ltip_delta' in filtered.columns else '—'} · "
             f"LTIP top-2 n={n_ltip}/{n_f}",
             "ATU Q3_60b future intent " + ("rising" if filtered['future_intent'].mean()>3 else "flat") if 'future_intent' in filtered.columns else "",
             CRIMSON, "Source: PET C3_35Z col 169 + Q3_30Z pre-baseline col 168")

    # 2. Topic gap — access and patient support
    topic_gap_avg = round(filtered['topic_gap_penalty'].mean(),2) if 'topic_gap_penalty' in filtered.columns else 0
    if topic_gap_avg > 0:
        _gap("TOPIC GAP · PET Q1_110Z vs Q1_140Z",
             "Access and patient support topics: more HCPs want them than are getting them",
             f"In PET, access/insurance was discussed in 21/104 visits but wanted in 22. "
             f"Patient support services discussed in 14/104 but wanted in 17. "
             "In the next visit: open with 'I'd like to walk you through the the manufacturer support programme Co-Pay and Bridge Programme — "
             "can I take 5 minutes on this today?'",
             f"Topic gap penalty: {topic_gap_avg:.2f} · Access: discussed=21 want=22 · Support: discussed=14 want=17",
             "PET Q1_110Z cols 97 (access) + 99 (support) vs Q1_140Z",
             AMBER, "Source: PET Q1_110Z + Q1_140Z across all 104 visits")

    # 3. VA gap — access-specific
    va_avg = round(filtered['any_va'].mean(),2) if 'any_va' in filtered.columns else 0
    access_va_avg = round(filtered['access_va'].mean(),1) if 'access_va' in filtered.columns else 0
    if access_va_avg < 1:
        _gap("ACCESS VA GAP · PET Q1_100Z",
             "Access-specific visual aids (patient support services, co-pay, toolkit) shown in < 1 visit on average",
             f"{round((filtered['any_va']==0).mean()*100):.0f}% of {sel_spec} {sel_sett} HCPs had NO VA shown at all. "
             "Recommendation: bring the manufacturer support programme leave-behind material to every call. "
             "The patient support services VA directly seeds the manufacturer support programme familiarity (Q3_260A) which is at avg "
             f"{round(filtered['s1_fam'].mean(),1) if 's1_fam' in filtered.columns else '—'}/5.",
             f"any_va avg = {va_avg:.0%} · access_va avg = {access_va_avg:.1f}/3 · "
             f"the manufacturer support programme fam avg = {round(filtered['s1_fam'].mean(),1) if 's1_fam' in filtered.columns else '—'}/5",
             "the manufacturer support programme progs known avg " + str(round(filtered['progs_known'].mean(),1) if 'progs_known' in filtered.columns else "—"),
             AMBER, "Source: PET Q1_100Z items 3/4/7 (access-specific VA)")

    # 4. Perception gap — MBC
    top_attr = round(filtered['top_attr_perf'].mean(),2) if 'top_attr_perf' in filtered.columns else 0
    attr_shift = round(filtered['attr_shift'].mean(),1) if 'attr_shift' in filtered.columns else 0
    if top_attr < 5.0:
        _gap("PERCEPTION GAP · ATU Q3_120 + PET Q3_40BZ",
             f"the study drug performance avg {top_attr}/7 — below 5.0 threshold for strong endorsement",
             f"Avg attribute shift in visit = {attr_shift}/17 attributes. "
             f"{round((filtered['attr_shift']==0).mean()*100):.0f}% of visits produced zero belief shift. "
             "Message priority: lead with PFS 61% vs placebo (V5) and TTNI 74% (V6). "
             "Use the the study drug efficacy VA to anchor the conversation.",
             f"Q3_40BZ attr shift avg = {attr_shift} · Q3_120 Vora perf avg = {top_attr}/7 · "
             f"overall perception avg = {round(filtered['overall_perception'].mean(),1) if 'overall_perception' in filtered.columns else '—'}/7",
             "Cap: MBC capped at 45 if attr_shift=0 (visit produced no belief movement)",
             NAVY, "Source: PET Q3_40BZ cols 173–189 + ATU Q3_120Z the study drug cols")

    # 5. DSE / classification gap
    dse_avg = round(filtered['dse'].mean(),2) if 'dse' in filtered.columns else 0
    ngs_avg  = round(filtered['ngs_rate'].mean()*100,0) if 'ngs_rate' in filtered.columns else 0
    if dse_avg < 0.5:
        _gap("DSE GAP · PET C1_18Z + ATU Q1_00Z",
             f"Only {round(dse_avg*100):.0f}% of HCPs in this segment applied DSE content to clinical decisions",
             f"DSE intent to act (C1_18Z 'Apply it to clinical decisions') = {round(dse_avg*100):.0f}%. "
             f"NGS testing rate avg = {ngs_avg:.0f}%. "
             "Open the call with IDH mutation classification and the NCCN 2025 update for GTR patients. "
             "WHO Grade 2 IDH-mutant classification is the patient identification entry point for all the study drug conversations.",
             f"C1_18Z DSE intent = {round(dse_avg*100):.0f}% · Q1_00Z NGS rate = {ngs_avg:.0f}% · "
             f"Q4_00Z belief alignment = {round(filtered['belief_align'].mean(),1) if 'belief_align' in filtered.columns else '—'}/7",
             "KCC = NGS(20%)+markers(15%)+beliefs(25%)+NCCN(15%)+DSE intent(10%)+testing barriers inv(10%)+denial(5%)",
             DGRAY, "Source: PET C1_18Z col 50 + ATU Q1_00Z + Q4_00Z")

    # 6. Patient demand gap
    pd_avg = round(filtered['patient_demand'].mean(),2) if 'patient_demand' in filtered.columns else 0
    if pd_avg < 0.5:
        _gap("PATIENT ENQUIRY GAP · ATU Q3_300Z + Q3_310Z",
             f"Patient demand score {pd_avg:.2f} — patients are not yet asking about the study drug",
             f"{round((filtered['patient_demand']<0.25).mean()*100):.0f}% have low patient demand (score < 0.25). "
             "Recommendation: provide patient-facing disease state materials and the study drug patient brochures. "
             "When patients ask about their IDH mutation, they are more likely to ask about targeted treatments.",
             f"Q3_300Z ask freq avg · Q3_310Z Rx impact avg · patient demand = {pd_avg:.2f} · "
             f"Q3_320Z conflict = {round(filtered['patient_conflict_pressure'].mean(),2) if 'patient_conflict_pressure' in filtered.columns else '—'}",
             "PE = ask freq(35%)+Rx impact(35%)+conflict inverted(20%)+support VA(10%)",
             BLUE, "Source: ATU Q3_300Z col 612 + Q3_310Z col 613 + Q3_320Z col 614")

    st.markdown(f"""
<div style="background:{LGRAY};border-radius:10px;padding:12px 16px;margin-top:12px">
  <div style="font-size:9px;text-transform:uppercase;letter-spacing:.16em;color:{DGRAY};font-weight:600;margin-bottom:4px">NOTE ON TARGET TYPE</div>
  <div style="font-size:11px;color:#334155">
    This card can only segment by <b>specialty</b> and <b>practice setting</b> — both available in ATU screener (S0_30Z + S0_60Z).
    Target type (Leader / Top Prospect / Co-Loc) requires the ZoomRx target list file. Once uploaded as a segment file via the sidebar, target type will be added as a third filter automatically.
  </div>
</div>""", unsafe_allow_html=True)
