# -*- coding: utf-8 -*-
"""
ToxWeb 實證醫學自動檢查
  1. 新文獻監測：到 PubMed 搜尋各主題「上次檢查之後」新發表的指引／共識／系統性回顧／統合分析／隨機試驗
  2. 網站自我檢查：已淘汰的劑量與引用是否再出現、參考文獻是否齊全、教學卡是否與專頁同步、站內連結
只產生報告，不修改網站。

用法：python tools/ebm_check.py [--since YYYY-MM-DD]
報告與狀態檔存放於 C:/Users/pan/Documents/ToxWeb-EBM/
"""
import io, os, re, sys, json, glob, time, datetime, urllib.request, urllib.parse, html

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.expanduser("~"), "Documents", "ToxWeb-EBM")
STATE = os.path.join(OUT, "state.json")
TODAY = datetime.date.today()

# ---------------------------------------------------------------- 主題 → 頁面
TOPICS = [
    ("organophosphate/", "有機磷／氨基甲酸鹽", '(organophosphate[ti] OR organophosphorus[ti] OR carbamate[ti] OR pralidoxime[ti])'),
    ("acetaminophen/", "乙醯胺酚", '(paracetamol[ti] OR acetaminophen[ti] OR acetylcysteine[ti])'),
    ("salicylates/", "水楊酸", '(salicylate[ti] OR "aspirin overdose"[ti])'),
    ("tca/", "三環抗鬱劑", '(tricyclic[ti] OR "sodium channel blocker"[ti])'),
    ("ccb-betablocker/", "CCB／β 阻斷劑", '("calcium channel blocker"[ti] OR "beta-blocker"[ti] OR "beta blocker"[ti] OR verapamil[ti] OR amlodipine[ti] OR "high-dose insulin"[ti])'),
    ("digoxin/", "毛地黃", '(digoxin[ti] OR "cardiac glycoside"[ti] OR oleander[ti])'),
    ("lithium/", "鋰鹽", '(lithium[ti])'),
    ("methanol/", "甲醇", '(methanol[ti] OR fomepizole[ti])'),
    ("ethylene-glycol/", "乙二醇", '("ethylene glycol"[ti] OR "toxic alcohol"[ti])'),
    ("cyanide/", "氰化物", '(cyanide[ti] OR hydroxocobalamin[ti])'),
    ("local-anesthetics/", "局部麻醉劑", '("local anesthetic"[ti] OR "local anaesthetic"[ti] OR "lipid emulsion"[ti])'),
    ("valproic-acid/", "Valproic acid", '(valproate[ti] OR valproic[ti])'),
    ("phenytoin/", "Phenytoin", '(phenytoin[ti])'),
    ("theophylline/", "茶鹼", '(theophylline[ti])'),
    ("bupropion/", "Bupropion", '(bupropion[ti])'),
    ("ssri/", "SSRI／血清素症候群", '("serotonin syndrome"[ti] OR "serotonin toxicity"[ti] OR citalopram[ti] OR escitalopram[ti])'),
    ("methotrexate/", "Methotrexate", '(methotrexate[ti] AND (glucarpidase[ti] OR toxicity[ti] OR overdose[ti]))'),
    ("glyphosate/", "嘉磷塞", '(glyphosate[ti])'),
    ("chlorfenapyr/", "克芬普", '(chlorfenapyr[ti])'),
    ("pyrethrin/", "除蟲菊", '(pyrethroid[ti] OR pyrethrin[ti])'),
    ("indoxacarb/", "因得克", '(indoxacarb[ti])'),
    ("ciguatera/", "熱帶魚毒", '(ciguatera[ti])'),
    ("aconitine/", "烏頭鹼", '(aconite[ti] OR aconitine[ti])'),
    ("h2s/", "硫化氫", '("hydrogen sulfide"[ti] OR "hydrogen sulphide"[ti])'),
    ("paraquat/", "巴拉刈", '(paraquat[ti])'),
    ("glufosinate/", "固殺草", '(glufosinate[ti])'),
    ("carbon-monoxide/", "一氧化碳／高壓氧", '("carbon monoxide"[ti])'),
    ("botulism/", "肉毒桿菌中毒", '(botulism[ti] OR botulinum[ti])'),
    ("amphetamine/", "安非他命", '(amphetamine[ti] OR methamphetamine[ti])'),
    ("nps/", "新興毒品／合成卡西酮", '(cathinone*[ti] OR mephedrone[ti] OR "new psychoactive substances"[ti] OR "novel psychoactive"[ti])'),
    ("anticoagulants/", "抗凝血劑", '(warfarin[ti] OR superwarfarin[ti] OR brodifacoum[ti] OR "anticoagulant rodenticide"[ti] OR andexanet[ti] OR idarucizumab[ti])'),
    ("opioids/", "鴉片類", '("opioid overdose"[ti] OR naloxone[ti])'),
    ("methemoglobinemia/", "變性血紅素血症", '(methemoglobinemia[ti] OR methaemoglobinaemia[ti] OR "methylene blue"[ti])'),
    ("sulfonylureas/", "磺醯脲類", '(sulfonylurea*[ti] OR glyburide[ti] OR glibenclamide[ti] OR glipizide[ti] OR gliclazide[ti] OR glimepiride[ti])'),
    ("iron/", "鐵劑", '(iron[ti] AND (poisoning[ti] OR overdose[ti] OR ingestion[ti] OR deferoxamine[ti]))'),
    ("ethanol/", "乙醇", '(ethanol[ti] OR alcohol[ti]) AND (intoxication[ti] OR poisoning[ti] OR "Wernicke"[ti] OR thiamine[ti])'),
    ("caustics/", "強酸強鹼", '(caustic*[ti] OR corrosive*[ti])'),
    ("mushrooms/", "毒菇", '(amatoxin*[ti] OR amanita[ti] OR "mushroom poisoning"[ti])'),
    ("tetrodotoxin/", "河豚毒", '(tetrodotoxin[ti] OR pufferfish[ti])'),
    ("amitraz/", "三亞蟎", '(amitraz[ti])'),
    ("avermectins/", "因滅汀／阿巴汀", '(abamectin[ti] OR emamectin[ti] OR avermectin*[ti])'),
    ("bentazone/", "本達隆", '(bentazone[ti] OR bentazon[ti])'),
    ("butachlor/", "丁基拉草／拉草", '(butachlor[ti] OR alachlor[ti])'),
    ("chlorophenoxy/", "氯苯氧基除草劑", '(chlorophenoxy[ti] OR "2,4-D"[ti] OR MCPA[ti])'),
    ("fipronil/", "芬普尼", '(fipronil[ti])'),
    ("lime-sulfur/", "石灰硫磺", '("lime sulfur"[ti] OR "calcium polysulfide"[ti])'),
    ("metaldehyde/", "聚乙醛", '(metaldehyde[ti])'),
    ("neonicotinoids/", "類尼古丁", '(neonicotinoid*[ti] OR imidacloprid[ti] OR acetamiprid[ti])'),
    ("phosphides/", "磷化物", '(phosphide[ti] OR phosphine[ti])'),
    ("tramadol/", "Tramadol", '(tramadol[ti])'),
    ("baclofen/", "Baclofen", '(baclofen[ti])'),
    ("gabapentinoids/", "Gabapentin／Pregabalin", '(gabapentin[ti] OR pregabalin[ti])'),
    ("carbamazepine/", "Carbamazepine", '(carbamazepine[ti])'),
    ("trazodone/", "Trazodone", '(trazodone[ti])'),
    ("antihistamines/", "抗組織胺 (Antihistamines)", '(diphenhydramine[ti] OR antihistamine*[ti])'),
    ("nsaids/", "非類固醇消炎止痛藥 (NSAIDs)", '(ibuprofen[ti] OR "mefenamic acid"[ti] OR NSAID*[ti]) AND (overdose OR poisoning)'),
    ("levothyroxine/", "甲狀腺素 (Levothyroxine)", '(levothyroxine[ti] OR thyroxine[ti]) AND (overdose OR poisoning OR ingestion)'),
    ("isoniazid/", "Isoniazid (INH)", '(isoniazid[ti]) AND (overdose OR poisoning)'),
    ("clonidine/", "Clonidine／α2 致效劑", '(clonidine[ti]) AND (overdose OR poisoning OR ingestion)'),
    ("chloroquine/", "Chloroquine／Hydroxychloroquine", '(chloroquine[ti] OR hydroxychloroquine[ti]) AND (overdose OR poisoning)'),
    ("caffeine/", "咖啡因 (Caffeine)", '(caffeine[ti]) AND (overdose OR poisoning)'),
    ("clozapine/", "Clozapine", '(clozapine[ti]) AND (overdose OR poisoning OR ingestion)'),
    ("lamotrigine/", "Lamotrigine（樂命達）", '(lamotrigine[ti]) AND (overdose OR poisoning)'),
    ("venlafaxine/", "Venlafaxine (SNRI) 過量", '(venlafaxine[ti]) AND (overdose OR poisoning)'),
    ("acei/", "ACE 抑制劑 (ACEI) 過量", '("ACE inhibitor"[ti] OR captopril[ti] OR enalapril[ti] OR lisinopril[ti]) AND (overdose OR poisoning)'),
    ("levetiracetam/", "Levetiracetam 過量", '(levetiracetam[ti]) AND (overdose OR poisoning)'),
    ("mirtazapine/", "Mirtazapine 過量", '(mirtazapine[ti]) AND (overdose OR poisoning)'),
    ("topiramate/", "Topiramate 過量", '(topiramate[ti]) AND (overdose OR poisoning)'),
    ("loperamide/", "Loperamide 過量／濫用", '(loperamide[ti]) AND (overdose OR abuse OR cardiotoxicity)'),
    ("ketamine/", "K他命 (Ketamine)", '(ketamine[ti]) AND (intoxication OR poisoning OR overdose OR recreational)'),
    ("mdma/", "搖頭丸 (MDMA/Ecstasy)", '(MDMA[ti] OR ecstasy[ti]) AND (toxicity OR poisoning OR hyponatremia OR hyperthermia)'),
    ("nitrous-oxide/", "笑氣 (Nitrous Oxide)", '("nitrous oxide"[ti]) AND (abuse OR recreational OR myelopathy OR neuropathy)'),
    ("dxm/", "Dextromethorphan (DXM)", '(dextromethorphan[ti]) AND (overdose OR abuse OR poisoning)'),
    ("ghb/", "GHB／GBL／1,4-BD", '(GHB[ti] OR "gamma-hydroxybutyrate"[ti] OR GBL[ti]) AND (intoxication OR overdose OR withdrawal)'),
    ("lsd-psilocybin/", "LSD 與西洛西賓（魔菇）", '(LSD[ti] OR psilocybin[ti] OR "hallucinogenic mushroom"[ti]) AND (intoxication OR poisoning OR emergency)'),
    ("poppers/", "亞硝酸酯（Rush／Poppers）", '(poppers[ti] OR "alkyl nitrite"[ti] OR "amyl nitrite"[ti]) AND (methemoglobinemia OR toxicity)'),
    ("alcohol-withdrawal/", "酒精戒斷：ASAM 2020 指引重點", '("alcohol withdrawal"[ti]) AND (benzodiazepine OR phenobarbital OR management)'),
    ("chs/", "大麻劇吐症候群 (CHS)", '("cannabinoid hyperemesis"[ti] OR "cannabis hyperemesis"[ti])'),
    ("etomidate/", "新興濫用物質（含喪屍煙彈）", '(etomidate[ti]) AND (abuse OR misuse OR vape OR hypokalemia)'),
    ("isopropanol/", "異丙醇 (Isopropanol)", '(isopropanol[ti] OR "isopropyl alcohol"[ti]) AND (poisoning OR ingestion OR toxicity)'),
    ("hydrocarbons/", "碳氫化合物（汽油／煤油）", '(hydrocarbon[ti] OR kerosene[ti] OR gasoline[ti]) AND (pneumonitis OR ingestion OR poisoning)'),
    ("ammonia/", "氨氣／氨水 (Ammonia)", '(ammonia[ti]) AND (inhalation OR ingestion OR exposure OR injury)'),
    ("formaldehyde/", "甲醛／福馬林 (Formaldehyde)", '(formalin[ti] OR formaldehyde[ti]) AND (ingestion OR poisoning)'),
    ("boric-acid/", "硼酸 (Boric acid)", '("boric acid"[ti] OR borate[ti]) AND (poisoning OR ingestion OR toxicity)'),
    ("hydrogen-peroxide/", "雙氧水 (Hydrogen peroxide)", '("hydrogen peroxide"[ti]) AND (ingestion OR embolism OR poisoning)'),
    ("simple-asphyxiants/", "單純窒息性氣體 (Simple asphyxiants)", '("simple asphyxiant"[ti] OR "nitrogen asphyxiation"[ti] OR "confined space"[ti]) AND (death OR hypoxia OR asphyxia)'),
    ("antidysrhythmics/", "抗心律不整藥過量 (Antidysrhythmic overdose)", '(flecainide[ti] OR propafenone[ti] OR amiodarone[ti]) AND (overdose[ti] OR poisoning[ti] OR intoxication[ti] OR toxicity[ti])'),
    ("betel-nut/", "檳榔 (Betel nut, Areca catechu)", '("betel nut"[ti] OR "areca nut"[ti] OR "betel quid"[ti] OR arecoline[ti]) AND (poisoning[ti] OR intoxication[ti] OR toxicity[ti] OR toxicities[ti] OR "acute"[ti])'),
    ("cannabis/", "大麻急性中毒 (Cannabis intoxication)", '(cannabis[ti] OR marijuana[ti] OR tetrahydrocannabinol[ti]) AND (intoxication[ti] OR poisoning[ti] OR ingestion[ti] OR ingestions[ti] OR edible*[ti])'),
    ("chlorine/", "氯氣 (Chlorine gas)", '("chlorine gas"[ti] OR chloramine[ti]) AND (poisoning[ti] OR inhalation[ti] OR exposure[ti])'),
    ("copper-sulfate/", "硫酸銅 (Copper sulfate)", '("copper sulfate"[ti] OR "copper sulphate"[ti] OR cupric[ti]) AND (poisoning[ti] OR intoxication[ti] OR hemolysis[ti])'),
    ("hazmat/", "毒化災：醫院端處置 (Hazardous materials incident: hospital response)", '("hazardous materials"[ti] OR hazmat[ti] OR "chemical incident"[ti] OR "chemical incidents"[ti]) AND (decontamination[tiab] OR "emergency department"[tiab] OR hospital[ti])'),
    ("melatonin/", "褪黑激素誤食 (Melatonin ingestion)", 'melatonin[ti] AND (overdose[ti] OR poisoning[ti] OR ingestion[ti] OR ingestions[ti] OR toxicity[ti])'),
    ("plant-food-poisoning/", "發芽馬鈴薯、未煮熟豆類、油桐子 (Plant food poisoning)", '(solanine[ti] OR "potato poisoning"[ti] OR phytohemagglutinin[ti] OR phytohaemagglutinin[ti] OR "kidney bean"[ti] OR "tung nut"[ti] OR "Aleurites fordii"[ti] OR "Vernicia fordii"[ti]) AND (poisoning[ti] OR intoxication[ti] OR outbreak[ti] OR toxicity[ti])'),
    ("smoke-inhalation/", "火場濃煙吸入 (Smoke inhalation)", '("smoke inhalation"[ti] OR "smoke inhalation injury"[ti]) AND (cyanide[tiab] OR "carbon monoxide"[tiab] OR airway[tiab] OR hydroxocobalamin[tiab])'),
    ("tmah/", "氫氧化四甲基銨 (TMAH)", '("tetramethylammonium hydroxide"[tiab] OR TMAH[ti]) AND (poisoning[tiab] OR dermal[tiab] OR exposure[tiab] OR toxicity[tiab])'),
    ("triphenyltin/", "三苯醋錫／有機錫 (Triphenyltin acetate)", '(triphenyltin[ti] OR organotin[ti]) AND (poisoning[ti] OR intoxication[ti] OR nephropathy[ti] OR toxicity[ti])'),
    ("body-packing/", "體內藏毒 (Body packing／stuffing)", '("body packing"[tiab] OR "body packer"[tiab] OR "body packers"[tiab] OR "body stuffer"[tiab] OR "body stuffers"[tiab] OR "body stuffing"[tiab])'),
    ("cholinesterase-inhibitors/", "失智症用藥過量 (Donepezil, Rivastigmine, Galantamine overdose)", '(donepezil[ti] OR rivastigmine[ti] OR galantamine[ti]) AND (overdose[ti] OR poisoning[ti] OR toxicity[ti] OR intoxication[ti])'),
    ("chromium/", "鉻酸／六價鉻 (Hexavalent chromium)", '(chromium[ti] OR dichromate[ti] OR "chromic acid"[ti]) AND (poisoning[ti] OR intoxication[ti] OR toxicity[ti])'),
    ("cocaine/", "古柯鹼 (Cocaine)", '(cocaine[ti]) AND (toxicity[ti] OR intoxication[ti] OR overdose[ti] OR "chest pain"[ti] OR poisoning[ti])'),
    ("cyanogenic-plants/", "木薯與含氰苷植物 (Cassava and cyanogenic plants)", '(cassava[ti] OR "apricot kernel*"[ti] OR amygdalin[ti] OR "cyanogenic glycoside*"[ti]) AND (cyanide[ti] OR poisoning[ti] OR toxicity[ti])'),
    ("jellyfish/", "水母螫傷 (Jellyfish sting)", '(jellyfish[ti] OR Physalia[ti] OR Irukandji[ti] OR cubozoa[ti]) AND (sting*[ti] OR envenom*[ti])'),
    ("licorice/", "甘草：假性醛固酮過多症 (Licorice-induced pseudoaldosteronism)", '(licorice[ti] OR liquorice[ti] OR glycyrrhizin[ti]) AND (pseudoaldosteronism[ti] OR hypokalemia[ti] OR hypokalaemia[ti] OR rhabdomyolysis[ti] OR hypertension[ti])'),
    ("methyl-salicylate/", "水楊酸甲酯／冬青油誤食 (Methyl salicylate)", '("methyl salicylate"[ti] OR "oil of wintergreen"[ti]) AND (poisoning[tiab] OR toxicity[tiab] OR ingestion[tiab] OR overdose[tiab])'),
    ("phenol/", "酚 (Phenol)", '(phenol[ti] OR "carbolic acid"[ti] OR cresol[ti]) AND (poisoning[ti] OR intoxication[ti] OR burn*[ti])'),
    ("phosgene/", "光氣 (Phosgene)", '(phosgene[ti]) AND (poisoning[ti] OR inhalation[ti] OR "lung injury"[ti] OR exposure[ti])'),
    ("tcm-toxic-herbs/", "中藥毒性藥材：硃砂、雄黃、斑蝥 (Toxic Chinese medicines: cinnabar, realgar, cantharidin)", '(cinnabar[ti] OR realgar[ti] OR cantharidin[ti]) AND (poisoning[ti] OR intoxication[ti] OR toxicity[ti] OR case[ti])'),
    ("toluene/", "甲苯／強力膠吸食 (Toluene)", '(toluene[ti] OR "glue sniffing"[ti]) AND (hypokalemia[tiab] OR acidosis[tiab] OR poisoning[ti] OR toxicity[ti])'),
    ("vitamin-d/", "維生素 D 過量 (Vitamin D toxicity)", '("vitamin D"[ti]) AND (toxicity[ti] OR intoxication[ti] OR overdose[ti] OR hypervitaminosis[ti])'),
    ("arsine/", "砷化氫 (Arsine)", '(arsine[ti]) AND (poisoning[ti] OR exposure[ti] OR hemolysis[ti])'),
    ("fumigants/", "燻蒸劑：溴化甲烷、硫醯氟 (Fumigants: methyl bromide, sulfuryl fluoride)", '("methyl bromide"[ti] OR "sulfuryl fluoride"[ti] OR fumigant*[ti]) AND (poisoning[ti] OR intoxication[ti] OR toxicity[ti] OR exposure[ti])'),
    ("sodium-nitrite/", "亞硝酸鈉中毒 (Sodium nitrite)", '("sodium nitrite"[ti]) AND (poisoning[ti] OR ingestion[ti] OR ingestions[ti] OR overdose[ti] OR suicide[ti] OR methemoglobinemia[ti] OR methaemoglobinaemia[ti])'),
    ("methylphenidate/", "Methylphenidate 誤食／過量 (Methylphenidate)", '(methylphenidate[ti]) AND (overdose[ti] OR poisoning[ti] OR ingestion[ti] OR exposures[ti] OR toxicity[ti])'),
    ("glp1-overdose/", "GLP-1 受體促效劑過量 (GLP-1 receptor agonist overdose)", '(semaglutide[ti] OR liraglutide[ti] OR tirzepatide[ti] OR dulaglutide[ti] OR exenatide[ti] OR "glucagon-like peptide-1 receptor agonist"[ti]) AND (overdose[ti] OR "dosing error"[ti] OR "administration errors"[ti] OR "poison centers"[ti])'),
    ("bromide/", "溴化物中毒 (Bromism)", '(bromism[ti] OR "bromide intoxication"[ti] OR bromvalerylurea[ti] OR bromisoval[ti]) AND (poisoning[tiab] OR intoxication[tiab] OR bromism[tiab])'),
    ("cartap/", "培丹／沙蠶毒素類殺蟲劑 (Cartap)", '(cartap[tiab] OR nereistoxin[tiab] OR thiocyclam[tiab]) AND (poisoning[tiab] OR intoxication[tiab] OR toxicity[ti])'),
    ("pendimethalin/", "施得圃 (Pendimethalin)", '(pendimethalin[ti] OR dinitroaniline[ti]) AND (poisoning[tiab] OR ingestion[tiab] OR intoxication[tiab])'),
    ("methylene-chloride/", "二氯甲烷／去漆劑 (Methylene chloride)", '("methylene chloride"[ti] OR dichloromethane[ti]) AND (poisoning[tiab] OR carboxyhemoglobin[tiab] OR intoxication[tiab])'),
    ("pokeweed-narcissus/", "誤食商陸與水仙（石蒜科） (Pokeweed and Amaryllidaceae ingestion)", '(pokeweed[ti] OR Phytolacca[ti] OR Narcissus[ti] OR daffodil*[ti] OR Lycoris[ti] OR lycorine[ti]) AND (poisoning[ti] OR intoxicat*[ti] OR ingestion[ti] OR toxicity[ti])'),
    ("caterpillar/", "毒蛾與毛毛蟲皮膚炎 (Lepidopterism / caterpillar dermatitis)", '(lepidopterism[ti] OR erucism[ti] OR "caterpillar dermatitis"[ti] OR (caterpillar*[ti] AND (envenom*[ti] OR sting*[ti] OR dermatitis[ti])))'),
    ("opioid-withdrawal/", "鴉片類戒斷 (Opioid withdrawal)", '("opioid withdrawal"[ti]) AND (emergency[ti] OR management[ti] OR treatment[ti])'),
    ("decongestants/", "感冒藥與鼻噴劑誤食：Pseudoephedrine 與 imidazoline 類 (Decongestant ingestion)", '(pseudoephedrine[ti] OR tetrahydrozoline[ti] OR oxymetazoline[ti] OR naphazoline[ti] OR imidazoline[ti]) AND (poisoning[ti] OR overdose[ti] OR ingestion[ti] OR toxicity[ti])'),
    ("beta-agonists/", "乙二型致效劑過量 (Albuterol／Salbutamol and related)", '(albuterol[ti] OR salbutamol[ti] OR terbutaline[ti] OR clenbuterol[ti]) AND (overdose[ti] OR poisoning[ti] OR ingestion[ti] OR toxicity[ti])'),
    ("barium/", "可溶性鋇鹽中毒 (Soluble barium salts)", '(barium[ti]) AND (poisoning[ti] OR intoxication[ti] OR ingestion[ti] OR toxicity[ti] OR hypokalemia[ti])'),
    ("bromate/", "溴酸鹽中毒（燙髮中和劑） (Bromates)", '(bromate[ti] OR bromates[ti]) AND (poisoning[ti] OR intoxication[ti] OR ingestion[ti] OR toxicity[ti])'),
    ("magnesium/", "高血鎂／鎂製劑過量 (Hypermagnesemia)", '(hypermagnesemia[ti] OR magnesium[ti]) AND (poisoning[ti] OR overdose[ti] OR toxicity[ti] OR intoxication[ti])'),
    ("salt-poisoning/", "食鹽中毒（高血鈉） (Sodium chloride)", '("salt poisoning"[ti] OR "sodium chloride"[ti] OR "salt intoxication"[ti]) AND (poisoning[ti] OR intoxication[ti] OR ingestion[ti] OR hypernatremia[ti] OR fatal[ti])'),
    ("vitamin-a/", "Vitamin A 過量 (Vitamin A)", '("vitamin A"[ti] OR "hypervitaminosis A"[ti] OR retinol[ti]) AND (poisoning[ti] OR overdose[ti] OR toxicity[ti] OR intoxication[ti])'),
    ("sglt2-inhibitors/", "SGLT2 抑制劑過量 (SGLT2 inhibitors)", '(dapagliflozin[ti] OR empagliflozin[ti] OR canagliflozin[ti] OR "SGLT2"[ti] OR "sodium-glucose cotransporter"[ti]) AND (overdose[ti] OR poisoning[ti] OR ingestion[ti] OR intoxication[ti])'),
    ("pepper-spray/", "辣椒水與催淚瓦斯 (Capsaicin and lacrimators)", '("pepper spray"[ti] OR "oleoresin capsicum"[ti] OR "tear gas"[ti] OR "riot control agents"[ti] OR lacrimator*[ti]) AND (exposure[tiab] OR injury[tiab] OR toxicity[tiab] OR decontamination[tiab])'),
    ("chlorinated-solvents/", "含氯溶劑：四氯化碳與三氯乙烯 (Carbon tetrachloride and trichloroethylene)", '("carbon tetrachloride"[ti] OR trichloroethylene[ti]) AND (poisoning[ti] OR intoxication[ti] OR ingestion[ti] OR "case report"[ti])'),
    ("fish-gallbladder/", "魚膽（草魚膽）中毒 (Fish gallbladder poisoning)", '("fish gallbladder"[tiab] OR "fish gall bladder"[tiab] OR "carp bile"[tiab] OR "carp gallbladder"[tiab] OR "snake gallbladder"[tiab] OR "snake bile"[tiab]) AND (poisoning[tiab] OR intoxication[tiab] OR "renal failure"[tiab] OR "kidney injury"[tiab] OR hepatitis[tiab])'),
    ("nail-remover/", "去光水與卸甲液：丙酮與 Acetonitrile (Acetone and acetonitrile)", '(acetonitrile[ti] OR acetone[ti]) AND (poisoning[ti] OR ingestion[ti] OR intoxication[ti] OR toxicity[ti])'),
    ("fungicides/", "殺菌劑：四氯異苯腈與免賴得 (Chlorothalonil and benomyl)", '(chlorothalonil[ti] OR benomyl[ti]) AND (poisoning[ti] OR dermatitis[ti] OR exposure[ti] OR toxicity[ti])'),
    ("cyanoacrylate/", "瞬間膠 (Cyanoacrylate)", '(cyanoacrylate[ti] OR "super glue"[ti] OR superglue[ti]) AND (eye[ti] OR eyelid*[ti] OR ingestion[ti] OR aspiration[ti] OR accidental[ti] OR inadvertent[ti])'),
    ("cationic-detergents/", "四級銨消毒劑 (Benzalkonium chloride)", '(benzalkonium[ti] OR "quaternary ammonium"[ti] OR "cationic detergent*"[ti] OR "cationic surfactant*"[ti]) AND (poisoning[ti] OR ingestion[ti] OR intoxication[ti])'),
    ("potassium-permanganate/", "過錳酸鉀 (Potassium permanganate)", '("potassium permanganate"[ti]) AND (poisoning[ti] OR ingestion[ti] OR intoxication[ti] OR toxicity[ti])'),
    ("minoxidil/", "Minoxidil 過量 (Minoxidil overdose)", '(minoxidil[ti]) AND (overdose[ti] OR poisoning[ti] OR intoxication[ti] OR ingestion[ti] OR toxicity[ti])'),
    ("chloral-hydrate/", "Chloral hydrate 過量 (Chloral hydrate overdose)", '("chloral hydrate"[ti]) AND (overdose[ti] OR poisoning[ti] OR intoxication[ti] OR toxicity[ti] OR dysrhythmia*[ti] OR arrhythmia*[ti])'),
    ("dinitrophenol/", "二硝基酚 (2,4-Dinitrophenol, DNP)", '(dinitrophenol[ti] OR "2,4-dinitrophenol"[ti] OR DNP[ti]) AND (poisoning[ti] OR toxicity[ti] OR fatal*[ti] OR death*[ti] OR overdose[ti])'),
    ("refrigerants/", "冷媒吸入 (Fluorinated hydrocarbons)", '(freon[ti] OR "fluorinated hydrocarbon"[ti] OR "fluorinated hydrocarbons"[ti] OR difluoroethane[ti] OR refrigerant[ti]) AND (poisoning[ti] OR inhalation[ti] OR abuse[ti] OR toxicity[ti] OR death[ti])'),
    ("mekp/", "過氧化丁酮 (MEKP)", '("methyl ethyl ketone peroxide"[ti] OR MEKP[ti]) AND (ingestion[tiab] OR poisoning[tiab] OR intoxication[tiab])'),
    ("rotenone/", "魚藤酮 (Rotenone)", '(rotenone[ti] OR derris[ti] OR "yam bean"[ti]) AND (poisoning[ti] OR ingestion[ti] OR intoxication[ti] OR fatal[ti] OR fatality[ti])'),
    ("sodium-azide/", "疊氮化鈉 (Sodium azide)", '("sodium azide"[ti] OR azide[ti]) AND (poisoning[ti] OR intoxication[ti] OR ingestion[ti] OR exposure[ti] OR toxicity[ti])'),
    ("nitrogen-oxides/", "氮氧化物吸入 (Nitrogen oxides)", '("nitrogen dioxide"[ti] OR "nitrogen oxides"[ti] OR "silo filler"[ti]) AND (poisoning[ti] OR inhalation[ti] OR "lung injury"[ti] OR exposure[ti])'),
    ("muscle-relaxants/", "肌肉鬆弛劑過量 (Skeletal muscle relaxants、Orphenadrine)", '("muscle relaxants"[ti] OR chlorzoxazone[ti] OR orphenadrine[ti] OR carisoprodol[ti] OR methocarbamol[ti]) AND (overdose[ti] OR poisoning[ti] OR toxicity[ti] OR intoxication[ti])'),
    ("water-beads/", "水晶寶寶 (Water beads)", '("water bead*"[tiab] OR "water-absorbing bead*"[tiab] OR "superabsorbent polymer*"[tiab]) AND (ingestion[tiab] OR obstruction[tiab] OR "foreign bod*"[tiab])'),
    ("metal-fume-fever/", "金屬燻煙熱 (Metal fume fever)", '("metal fume fever"[ti] OR "zinc oxide fume"[ti])'),
    ("ppd/", "染髮劑／PPD (Paraphenylenediamine)", '(paraphenylenediamine[ti] OR "hair dye"[ti]) AND (poisoning OR ingestion)'),
    ("2-chloroethanol/", "葡萄催芽劑 (2-Chloroethanol)", '("2-chloroethanol"[ti] OR "ethylene chlorohydrin"[ti])'),
    ("colchicine/", "秋水仙鹼 (Colchicine)", '(colchicine[ti]) AND (poisoning OR overdose OR toxicity)'),
    ("castor-abrin/", "蓖麻籽與雞母珠", '(ricin[ti] OR abrin[ti] OR "castor bean"[ti] OR "abrus precatorius"[ti]) AND (poisoning OR ingestion)'),
    ("datura/", "大花曼陀羅", '(datura[ti] OR brugmansia[ti]) AND (poisoning OR intoxication)'),
    ("hymenoptera/", "蜂螫", '(wasp[ti] OR hornet[ti] OR "bee sting"[ti] OR "bee stings"[ti]) AND (acute kidney injury OR rhabdomyolysis OR envenomation)'),
    ("scombroid/", "組織胺魚中毒", '(scombroid[ti] OR "histamine fish poisoning"[ti])'),
    ("alocasia/", "姑婆芋", '(alocasia[ti] OR dieffenbachia[ti]) AND (poisoning OR ingestion)'),
    ("starfruit/", "楊桃", '("star fruit"[ti] OR starfruit[ti] OR carambola[ti]) AND (intoxication OR poisoning OR neurotoxicity)'),
    ("bean-yam/", "豆薯", '(pachyrhizus[ti] OR "jicama"[ti] OR rotenone[ti]) AND (poisoning OR intoxication)'),
    ("strychnine/", "馬錢子", '(strychnine[ti] OR "nux vomica"[ti] OR "Strychnos"[ti]) AND (poisoning OR intoxication)'),
    ("toad-venom/", "蟾蜍／蟾酥", '(toad[ti] OR bufadienolide*[ti] OR "chan su"[ti]) AND (poisoning OR toxicity)'),
    ("podophyllotoxin/", "八角蓮", '(podophyll*[ti] OR bajiaolian[ti] OR dysosma[ti]) AND (poisoning OR intoxication)'),
    ("gelsemium/", "鉤吻", '(gelsemium[ti]) AND (poisoning OR intoxication)'),
    ("psp/", "麻痺性貝毒", '("paralytic shellfish"[ti] OR saxitoxin[ti]) AND (poisoning OR outbreak)'),
    ("stonefish/", "石頭魚／獅子魚", '(stonefish[ti] OR lionfish[ti] OR scorpionfish[ti]) AND (envenomation OR sting*)'),
    ("sea-urchin/", "海膽刺傷", '("sea urchin"[ti]) AND (injur* OR puncture OR spine*)'),
    ("centipede/", "蜈蚣咬傷", '(centipede[ti]) AND (envenomation OR bite*)'),
    ("fire-ant/", "紅火蟻", '("fire ant"[ti] OR "fire ants"[ti] OR solenopsis[ti]) AND (sting* OR anaphylaxis)'),
    ("spider-bite/", "蜘蛛咬傷", '(latrodectus[ti] OR "widow spider"[ti] OR macrothele[ti]) AND (envenomation OR bite*)'),
    ("paederus/", "隱翅蟲皮膚炎", '(paederus[ti]) AND dermatitis'),
    ("ginkgo-seed/", "銀杏果", '(ginkgo[ti]) AND (seed* OR nut*) AND (poisoning OR seizure*)'),
    ("button-battery/", "鈕扣電池", '(button[ti] OR disc[ti] OR coin[ti]) AND batter*[ti] AND (ingestion OR esophag*)'),
    ("magnets/", "磁鐵誤食", 'magnet*[ti] AND ingestion[ti]'),
    ("laundry-pods/", "洗衣膠囊", '(laundry[ti] OR detergent[ti]) AND (pod*[ti] OR capsule*[ti] OR packet*[ti])'),
    ("essential-oils/", "精油與樟腦", '("essential oil*"[ti] OR camphor[ti] OR eucalyptus[ti]) AND (poisoning OR ingestion OR toxicity)'),
    ("deet/", "DEET", '(DEET[ti] OR diethyltoluamide[ti]) AND (poisoning OR toxicity OR exposure*)'),
    ("fluoride/", "含氟牙膏", 'fluoride[ti] AND (ingestion OR poisoning OR toxicity) AND child*'),
    ("desiccants/", "乾燥劑與除濕劑", '(desiccant*[ti] OR "silica gel"[ti] OR "calcium oxide"[ti] OR "calcium chloride"[ti]) AND (ingestion OR poisoning)'),
    ("oral-contraceptives/", "避孕藥誤食", '(contracepti*[ti]) AND (ingestion*[ti] OR overdose[ti] OR poisoning[ti])'),
    ("lead/", "鉛中毒", '(lead[ti]) AND (poisoning[ti] OR chelation[ti] OR encephalopathy[ti])'),
    ("mercury/", "汞中毒", '(mercury[ti] OR methylmercury[ti] OR mercuric[ti]) AND (poisoning[ti] OR toxicity[ti] OR intoxication[ti])'),
    ("arsenic/", "砷中毒", '(arsenic[ti]) AND (poisoning[ti] OR toxicity[ti] OR intoxication[ti])'),
    ("thallium/", "鉈中毒", 'thallium[ti] AND (poisoning[ti] OR toxicity[ti] OR intoxication[ti])'),
    ("mothballs/", "樟腦丸", '(naphthalene[ti] OR mothball*[ti] OR paradichlorobenzene[ti]) AND (poisoning OR ingestion OR hemolysis)'),
    ("nicotine/", "尼古丁", '(nicotine[ti] OR e-liquid*[ti] OR "e-cigarette"[ti]) AND (poisoning[ti] OR ingestion*[ti] OR intoxication[ti])'),
    ("aristolochic-acid/", "馬兜鈴酸", 'aristolochic[ti] AND (nephropathy OR carcinoma OR exposure)'),
    ("antipsychotics/", "抗精神病藥", '(antipsychotic*[ti] OR neuroleptic*[ti] OR olanzapine[ti]) AND (overdose[ti] OR poisoning[ti])'),
    ("snakebite/", "毒蛇咬傷", '(snakebite*[ti] OR envenom*[ti] OR antivenom*[ti]) AND Taiwan'),
    ("ecg-overdose/", "中毒心電圖", '(electrocardiogra*[ti] OR QRS[ti] OR QT[ti]) AND (poisoning[ti] OR overdose[ti])'),
    ("antidote-table/", "解毒劑速查表", 'antidote*[ti] AND (poisoning OR overdose) AND (review[pt] OR guideline[pt])'),
    ("insulin/", "胰島素過量", 'insulin[ti] AND (overdose[ti] OR poisoning[ti] OR self-poisoning[ti])'),
    ("（首頁）秋水仙鹼", "秋水仙鹼", '(colchicine[ti])'),
    ("metformin/", "Metformin", '(metformin[ti] AND ("lactic acidosis"[ti] OR overdose[ti] OR poisoning[ti]))'),
    ("（首頁）Carbamazepine", "Carbamazepine", '(carbamazepine[ti])'),
    ("（全站）活性碳", "活性碳／腸胃道除污", '("activated charcoal"[ti] OR "gastrointestinal decontamination"[ti] OR "whole bowel irrigation"[ti])'),
    ("（全站）體外移除", "EXTRIP／透析", '(EXTRIP[ti] OR "extracorporeal treatment"[ti])'),
]
POISON_CTX = '(poisoning[ti] OR overdose[ti] OR toxicity[ti] OR intoxication[ti] OR ingestion[ti] OR exposure[ti] OR antidote*[ti] OR EXTRIP[ti] OR poisoning[mh])'
EVIDENCE = ('("practice guideline"[pt] OR guideline[pt] OR "consensus development conference"[pt] '
            'OR "systematic review"[pt] OR "meta-analysis"[pt] OR "randomized controlled trial"[pt] '
            'OR guideline*[ti] OR consensus[ti] OR recommendation*[ti] OR "position statement"[ti])')
# 不需要毒物情境限定的主題（標題本身就是毒物學）
NO_CTX = {"（全站）體外移除", "（全站）活性碳", "chlorfenapyr/", "indoxacarb/", "ciguatera/", "paraquat/", "glufosinate/"}
# 永遠要看的權威來源（不論主題）
AUTHORITY = [
    ("AHA 復甦指引（中毒）", '"American Heart Association"[ti] AND (poisoning[ti] OR toxicolog*[ti] OR "special circumstances"[ti])'),
    ("CTRC 毒物學建議合作組織", '"Clinical Toxicology Recommendations Collaborative"'),
    ("AACT／EAPCCT 立場聲明", '("American Academy of Clinical Toxicology" OR EAPCCT) AND (position[ti] OR guideline*[ti] OR recommendation*[ti])'),
]

# ---------------------------------------------------------------- 網站自我檢查規則
RETIRED = [  # (字串, 說明) —— 已依指引修正、不應再出現的寫法
    ("由乙醯膽鹼酯酶代謝", "Succinylcholine 由血漿（假性）膽鹼酯酶水解，非乙醯膽鹼酯酶（PMID 12190811）"),
    ("2–5 mg IV", "Atropine 舊首劑（AHA 2025：1–2 mg）"),
    ("2-5mg IV", "Atropine 舊首劑（AHA 2025：1–2 mg）"),
    ("2 mg to 5 mg", "Atropine 舊首劑（AHA 2025：1–2 mg）"),
    ("不是心跳數字", "Atropine 舊終點說法（AHA 2025 終點含心搏過緩改善）"),
    ("不是心跳速率恢復正常", "Atropine 舊終點說法"),
    ("500 mg/h", "PAM 舊維持劑量（AHA 2025：1 g/h）"),
    ("8–10 mg/kg/hr", "PAM 舊維持劑量（AHA 2025：1 g/h）"),
    ("8-10 mg/kg/hr", "PAM 舊維持劑量（AHA 2025：1 g/h）"),
    ("Acetadote", "已移除之外國產品（台灣未核准）"),
    ("AHA 2023", "已有 AHA 2025 版"),
    ("AHA) 2023", "已有 AHA 2025 版"),
    ("依摘要整理", "CTRC 已取得全文，應依 Table 4"),
    ("或 <b>Amiodarone</b>", "TCA 已移除 Amiodarone"),
    ("傳導阻斷可用 Phenytoin", "毛地黃已改為心室性心律不整"),
    ("中重度應盡快給予", "PAM 舊寫法（已改為 Class 2a 並呈現療效爭議）"),
    ("PAM 治療可望預防", "中間型症候群舊說法（臨床證據不足）"),
    ("（不是看心跳）", "Atropine 舊終點說法"),
    ("補鉀、大量輸液", "水楊酸應避免體液過載"),
    ("相對 —— <b>G6PD", "G6PD 全站維持禁用"),
    ("透析絕對適應症", "鋰鹽 EXTRIP 分級已改為建議／提議"),
    ("絕對適應症</th>", "鋰鹽 EXTRIP 分級已改為建議／提議"),
    ("應施打多價抗蛇毒血清", "國內無海蛇專用或多價抗蛇毒血清"),
    ("清大王水案即為", "清大王水案與鉈無關；鉈中毒案例為北京清華朱令案"),
    ("涉及毒物：有機磷農藥 (Parathion)", "枋寮案毒物為氰化物"),
    ("可採間歇性血液透析</b>。", "Baclofen EXTRIP：急性過量不建議體外移除"),
]
RETIRED_RE = [  # 需要用正規表示式判斷的淘汰寫法
    (r"(?<!並非)(?:升糖素|Glucagon)[^。<]{0,14}首選", "升糖素「首選」舊說法（AHA 2025：Class 2a，並非首選）"),
]
EXCLUDE = (' NOT (dog[ti] OR dogs[ti] OR cats[ti] OR canine[ti] OR feline[ti] OR rodent*[ti] OR mice[ti] OR rats[ti] OR zebrafish[ti] '
           'OR prenatal[ti] OR "in utero"[ti] OR pregnancy[ti] OR malaria[ti] OR mosquito*[ti] OR polymorphism*[ti] OR veterinary[ti])')
REVIEW_MONTHS = 12   # 頁面超過幾個月未更新即提醒複核


def pubmed(query, since, until, retmax=25):
    """以 PubMed 收錄日期 [edat] 篩選，回傳 (總數, 文獻清單)。不送出任何個人資料。"""
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    term = "(%s) AND %s:%s[edat]" % (query, since.replace("-", "/"), until.replace("-", "/"))
    def get(url):
        last = None
        for attempt in range(3):
            try:
                time.sleep(0.4)          # NCBI 無金鑰時每秒上限 3 次
                with urllib.request.urlopen(url, timeout=60) as r:
                    return json.load(r)
            except Exception as e:
                last = e; time.sleep(2)
        raise last
    s = get(base + "esearch.fcgi?" + urllib.parse.urlencode(
        {"db": "pubmed", "term": term, "retmode": "json", "retmax": retmax, "sort": "pub_date", "tool": "toxweb_ebm_check"}))
    ids = s["esearchresult"].get("idlist", [])
    n = int(s["esearchresult"].get("count", 0))
    if not ids:
        return n, []
    d = get(base + "esummary.fcgi?" + urllib.parse.urlencode(
        {"db": "pubmed", "id": ",".join(ids), "retmode": "json", "tool": "toxweb_ebm_check"}))["result"]
    out = []
    for i in ids:
        r = d.get(i, {})
        doi = next((a["value"] for a in r.get("articleids", []) if a.get("idtype") == "doi"), "")
        out.append({"pmid": i, "doi": doi, "title": r.get("title", ""), "journalTitle": r.get("fulljournalname") or r.get("source", ""),
                    "firstPublicationDate": r.get("pubdate", ""), "pubType": ", ".join(r.get("pubtype", []))})
    return n, out


def load_state():
    if os.path.exists(STATE):
        return json.load(io.open(STATE, encoding="utf-8"))
    return {"last_run": None, "seen": []}


def literature(since, seen):
    until = TODAY.isoformat()
    found, errors = [], []
    jobs = [(slug, name, "(" + (q if slug in NO_CTX else "%s AND %s" % (q, POISON_CTX)) + " AND " + EVIDENCE + ")" + EXCLUDE) for slug, name, q in TOPICS]
    jobs += [("（權威來源）", name, q) for name, q in AUTHORITY]
    for slug, name, q in jobs:
        try:
            n, rs = pubmed(q, since, until)
        except Exception as e:
            errors.append("%s：%s" % (name, e)); continue
        for r in rs:
            key = r.get("pmid") or r.get("doi")
            if not key or key in seen:
                continue
            found.append({"key": key, "page": slug, "topic": name, "title": r.get("title", "").strip(),
                          "journal": r.get("journalTitle", ""), "date": r.get("firstPublicationDate", ""),
                          "pmid": r.get("pmid", ""), "doi": r.get("doi", ""), "types": r.get("pubType", "")})
    # 同一篇可能命中多個主題 → 合併
    merged = {}
    for f in found:
        m = merged.setdefault(f["key"], dict(f, topics=[]))
        if f["topic"] not in m["topics"]:
            m["topics"].append(f["topic"])
    return list(merged.values()), errors


def site_checks():
    issues = []
    pages = [os.path.join(SITE, "index.html")] + sorted(glob.glob(os.path.join(SITE, "*", "index.html")))
    texts = {}
    for f in pages:
        rel = os.path.relpath(f, SITE).replace("\\", "/")
        texts[rel] = io.open(f, encoding="utf-8").read()
    # 1. 已淘汰寫法
    for rel, t in texts.items():
        for s, why in RETIRED:
            if s in t:
                issues.append(("已淘汰寫法再出現", rel, "「%s」— %s" % (s, why)))
        for rx, why in RETIRED_RE:
            m = re.search(rx, t)
            if m:
                issues.append(("已淘汰寫法再出現", rel, "「%s」— %s" % (m.group(0), why)))
    # 2. 臨床子頁：參考資料與更新日期
    clinical = [r for r in texts if r.count("/") == 1 and r.split("/")[0] not in ("toxidrome", "antidote", "referral", "sop", "teach", "assessment", "parallel-forms")]
    for rel in clinical:
        t = texts[rel]
        if "參考與說明" not in t:
            issues.append(("缺參考資料", rel, "沒有「參考與說明」段落"))
        m = re.search(r'"dateModified": "(\d{4})-(\d{2})-(\d{2})"', t)
        if m:
            d = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            months = (TODAY.year - d.year) * 12 + TODAY.month - d.month
            if months >= REVIEW_MONTHS:
                issues.append(("超過 %d 個月未複核" % REVIEW_MONTHS, rel, "最後更新 %s" % d.isoformat()))
            v = re.search(r"頁面最後更新：(\d{4}) 年 (\d{1,2}) 月 (\d{1,2}) 日", t)
            if v and datetime.date(int(v.group(1)), int(v.group(2)), int(v.group(3))) != d:
                issues.append(("更新日期不一致", rel, "頁面寫 %s 年 %s 月 %s 日，但 dateModified 為 %s" % (v.group(1), v.group(2), v.group(3), d.isoformat())))
    # 3. 站內連結
    for rel, t in texts.items():
        base = os.path.dirname(os.path.join(SITE, rel))
        for h in set(re.findall(r'href="([^"]+)"', t)):
            if h.startswith(("http", "mailto:", "tel:", "data:", "javascript", "#")) or "${" in h or "'" in h or "+" in h:
                continue
            path = h.split("#")[0]
            tgt = os.path.normpath(os.path.join(base, path))
            if os.path.isdir(tgt):
                tgt = os.path.join(tgt, "index.html")
            if not os.path.exists(tgt):
                issues.append(("站內連結失效", rel, h))
    # 4. 教學檢核卡是否與專頁同步（重新產生到暫存比對）
    try:
        gen = os.path.join(SITE, "tools", "build_teach.py")
        cur = texts.get("teach/index.html", "")
        src = io.open(gen, encoding="utf-8").read().replace(
            'io.open(ROOT + r"\\teach\\index.html", "w", encoding="utf-8", newline="").write(out)',
            'globals()["_OUT"] = out')
        g = {"__name__": "__ebm__"}
        exec(compile(src, gen, "exec"), g)
        if g.get("_OUT") and g["_OUT"] != cur:
            issues.append(("教學檢核卡未同步", "teach/index.html", "專頁內容已改，請重跑 tools/build_teach.py"))
    except Exception as e:
        issues.append(("教學檢核卡檢查失敗", "tools/build_teach.py", str(e)[:120]))
    return issues


def main():
    os.makedirs(OUT, exist_ok=True)
    st = load_state()
    since = None
    if "--since" in sys.argv:
        since = sys.argv[sys.argv.index("--since") + 1]
    since = since or st.get("last_run") or "2025-07-01"
    seen = set(st.get("seen", []))

    papers, errors = literature(since, seen)
    issues = site_checks()

    # ---- 報告（Markdown）
    L = ["# ToxWeb 實證醫學自動檢查報告", "",
         "- 檢查日期：%s" % TODAY.isoformat(),
         "- 文獻搜尋區間：%s 至 %s（PubMed 收錄日期；指引、共識、系統性回顧、統合分析、隨機試驗）" % (since, TODAY.isoformat()),
         "- 本報告只列出待複核項目，**不會自動修改網站**。", ""]
    L += ["## 一、網站自我檢查（%d 項）" % len(issues), ""]
    if issues:
        L += ["| 類別 | 頁面 | 說明 |", "|---|---|---|"] + ["| %s | %s | %s |" % i for i in issues]
    else:
        L.append("全部通過：無淘汰寫法再出現、參考資料齊全、站內連結正常、教學檢核卡已同步。")
    L += ["", "## 二、新發表文獻（%d 篇，待判讀是否影響網站內容）" % len(papers), ""]
    if papers:
        papers.sort(key=lambda p: (p["page"], p["date"]), reverse=False)
        cur = None
        for p in papers:
            if p["page"] != cur:
                cur = p["page"]; L += ["", "### %s　%s" % (p["page"], "、".join(p["topics"]))]
            link = ("https://pubmed.ncbi.nlm.nih.gov/%s/" % p["pmid"]) if p["pmid"] else ("https://doi.org/%s" % p["doi"] if p["doi"] else "")
            L.append("- %s（%s，%s）%s" % (html.unescape(p["title"]), p["journal"], p["date"], " " + link if link else ""))
    else:
        L.append("搜尋區間內沒有新的指引、共識或高等級研究。")
    if errors:
        L += ["", "## 搜尋錯誤", ""] + ["- " + e for e in errors]
    report = os.path.join(OUT, "EBM檢查_%s.md" % TODAY.isoformat())
    io.open(report, "w", encoding="utf-8").write("\n".join(L) + "\n")

    # 候選文獻清單（給後續逐篇判讀用）
    io.open(os.path.join(OUT, "candidates_%s.json" % TODAY.isoformat()), "w", encoding="utf-8").write(
        json.dumps(papers, ensure_ascii=False, indent=1))

    if not errors:   # 搜尋成功才推進檢查日期，避免漏掉
        st["last_run"] = TODAY.isoformat()
        st["seen"] = sorted(seen | {p["key"] for p in papers})
        io.open(STATE, "w", encoding="utf-8").write(json.dumps(st, ensure_ascii=False))
    print("REPORT=%s" % report)
    print("ISSUES=%d PAPERS=%d ERRORS=%d" % (len(issues), len(papers), len(errors)))


if __name__ == "__main__":
    main()
