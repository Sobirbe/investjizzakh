import json, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
if (R/"data/investors.json").exists() and "--force" not in sys.argv:
    sys.exit("Data files are curated by hand. This script would overwrite them; pass --force only after backing them up.")
def dump(n, o): (R/"data"/n).write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")
S = json.loads((R/"data/sources.json").read_text())
D = "1 January 2027"; D0 = "31 December 2026"
S = {k: v[:3] + [v[3] if len(v) > 3 else D0] for k, v in S.items()}
def s(k, url, name, date, checked=D): S[k] = [url, name, date, checked]
s("gide","https://api-portal.gov.uz/uploads/16/2026/07/13/362c4fb9-fcc0-af1e-b737-4cf995e9289c_media_.pdf","Guide for foreign investors","1 Jul 2026")
s("zru","https://lex.uz/docs/4664144","Law on Investments, lex.uz","ZRU-598, as amended")
s("faq","https://invest.gov.uz/en/guide/faq","invest.gov.uz FAQ","undated")
s("pwc","https://taxsummaries.pwc.com/republic-of-uzbekistan/corporate/tax-credits-and-incentives","PwC Tax Summaries","undated",D0)
s("bux","https://buxgalter.uz/publish/doc/text214347_chto_izmenitsya_v_uzbekistane_v_aprele_2026_goda","buxgalter.uz (in Russian), Tax Code art. 473","2026")
s("tax27","https://tafs.uz/en/2026/12/22/senate-approves-uzbekistans-2027-budget-expenditures-of-about-465-trillion-soums","tafs.uz, Senate vote on 2027 budget","22 Dec 2026")
s("soc27","https://www.uzdaily.uz/en/uzbekistan-plans-5-excise-hikes-on-alcohol-tobacco-and-fuel/","UzDaily, 2027 draft budget policy","Dec 2026")
s("minw","https://sodst.ca/tpost/esvt9pu911-uzbekistan-payroll-taxes-in-2026-employe","SODST payroll note","from 1 Sep 2026")
s("tou","https://www.spot.uz/en/2026/09/27/energy-tariff-shift","Spot.uz","27 Sep 2026")
s("orange","https://uza.uz/ar/posts/140-million-agro-industrial-complex-to-be-built-in-jizzakh_931612","UzA","3 Nov 2026")
s("wte","https://www.gazeta.uz/oz/2026/09/18/waste-to-energy/","Gazeta.uz (in Uzbek)","18 Sep 2026")
s("keco","https://kun.uz/en/news/2024/10/16/south-korea-to-build-62-million-waste-recycling-plant-in-jizzakh-region","Kun.uz","16 Oct 2024")
s("pq35","https://lex.uz/uz/docs/-8028084","lex.uz, PQ-35","30 Jan 2026")
s("cenlive","https://www.uzdaily.uz/en/uzbekistan-launches-550-mw-power-plant-in-jizzakh-region/","UzDaily","20 Nov 2026")
s("gem","https://www.gem.wiki/Cengiz_Enerji_Jizzakh_CHP_power_station","Global Energy Monitor wiki","2026")
s("sezreg","https://invest.gov.uz/?p=541","invest.gov.uz, zone procedure","undated","search extract only")
s("agency","https://invest.gov.uz/wp-content/uploads/Prezentatsiya-ANG-ZHizzah_compressed-1.pdf","Jizzakh project presentation, invest.gov.uz","undated","search extract only")
for k in ["pq35","loc","gem","bux","soc27"]: S[k][3] = "search extract only"
s("bydq","https://www.uzdaily.uz/en/byd-begins-ckd-production-of-the-yuan-up-in-uzbekistan-plans-to-double-plant-capacity-to-100000-vehicles/","UzDaily","22 Dec 2026")
s("myq","https://www.yidaiyilu.gov.cn/p/0MKS58UL.html","People's Daily via yidaiyilu.gov.cn (in Chinese)","24 Jan 2024")
dump("sources.json", S)

I = [
 ["BYD Uzbekistan Factory","China and Uzbekistan","Automotive","Operating","Electric and hybrid cars. Over 41,000 built, 1 January to 20 December 2026. Plans to double capacity to 100,000 a year.","byd",0],
 ["ADM Jizzakh","Uzbekistan, foreign brands","Automotive","Operating","Vehicle assembly. A hybrid and EV line of about $100 million is under construction.","adm",0],
 ["Mingyuan Silk Road","China","Building materials and glass","Operating","Glass lines of 120 and 185 tonnes a day; a 500-tonne line was under construction (2024).","glass",0],
 ["Huaxin Cement Jizzakh","China","Building materials and glass","Operating","Cement, 1.2 million tonnes a year; about $150 million invested.","cem",1],
 ["China Huadian","China","Energy and utilities","Operating","500 MW solar. Full commercial operation reported from May 2026.","hua",2],
 ["Masdar","United Arab Emirates","Energy and utilities","Operating","220 MW solar power.","infra",3],
 ["Cengiz Holding (Cenergo)","Türkiye","Energy and utilities","Operating","550 MW gas power plant. Supplying electricity to the national grid since 20 November 2026.","cenlive",4],
 ["CCECC and Cevia Enviro","China","Energy and utilities","Planned","Municipal waste incineration with power generation: $130 million, 1,000 tonnes of waste a day, 2026 to 2028, on 10.8 ha in Gozgontepa mahalla, Sharaf Rashidov district.","wte",None],
 ["Korea Environment Corporation (K-eco)","South Korea","Energy and utilities","Planned","Landfill gas recovery: a $6.2 million grant agreement signed in October 2024 for four years. Progress and commissioning not confirmed.","keco",None],
 ["Shaanxi Orange Industrial","China","Agri-food","Planned","Agro-industrial complex, $140 million, about 1,000 jobs, 2026 to 2030.","orange",None]]
dump("investors.json", [dict(zip(["name","from","sector","status","what","src","point"], x)) for x in I])
dump("points.json", [[40.116,67.842,"Jizzakh city: BYD, ADM, Mingyuan"],[40.386,67.818,"Zafarobod district: Huaxin Cement"],[40.419,67.179,"Forish district: China Huadian"],[40.13,67.55,"Gallaorol district: Masdar"],[40.092,67.943,"Sharaf Rashidov district: Cengiz power plant"]])
