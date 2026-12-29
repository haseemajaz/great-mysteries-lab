"""AI declared. Exact reconciliation of counts quoted in public search/fetch text on 2026-12-29.
Inputs are transcribed numbers only. No site code was fetched or run."""
import json, pathlib
domains={"Formal":2708,"Physical":1787,"Social":851,"Health":759,"Life":442,"Arts & Humanities":134}
sources={"OpenAlex":5174,"Wikipedia unsolved lists":1048,"arXiv":433,"curated flagships":23}
quoted={"homepage_open_problems_snippet":6234,"explore_all_problems":6681,"readme_claim_min":6680,"problems_page_catalog_entries":2235,"dead_ends_mapped":95,"machine_checked_total_snippet":130,"research_subfields_snippet":296,"scinet_subfields_total":318,"scinet_subfields_mapped_readme":287}
d=sum(domains.values()); s=sum(sources.values())
res={"ai_declared":True,"solved":0,"claims":0,"spend_usd":0,
 "domain_counts_commonworld":domains,"domain_sum":d,
 "domain_shares_pct":{k:round(100*v/d,2) for k,v in domains.items()},
 "source_counts_commonworld":sources,"source_sum":s,
 "source_sum_minus_domain_sum":s-d,
 "quoted_counts":quoted,
 "explore_minus_homepage_open":quoted["explore_all_problems"]-quoted["homepage_open_problems_snippet"],
 "explore_minus_problems_page_catalog":quoted["explore_all_problems"]-quoted["problems_page_catalog_entries"],
 "subfield_coverage_pct_readme":round(100*287/318,2),
 "checks":{"domain_sum_equals_6681":d==6681,"source_sum_equals_domain_sum":s==d,"six_domains":len(domains)==6}}
pathlib.Path(__file__).with_name("results.json").write_text(json.dumps(res,indent=2)+"\n")
print(json.dumps(res,indent=2))
