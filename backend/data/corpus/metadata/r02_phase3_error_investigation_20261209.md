# R02 Phase 3 Error Investigation

## Scope and evidence

This report uses the supplied Phase 3 result and metric CSVs, the current Phase 2 judgment CSV (now 133 rows total), the R02 worksheet, the 2026-12-08 R02 coverage audit, and canonical `all_chunks.jsonl`. It also inspects the read-only retrieval and normalizer logic to explain method differences. No experiment was rerun and no judgment was inferred from text.

The earlier coverage audit records 12 R02 judgments as of its review date. Seven user-approved judgments were subsequently added, so the current judgment CSV has **19 R02 pairs: 11 relevant (grades 1 or 2) and 8 irrelevant (grade 0)**. The worksheet still labels the seven approval candidates as previously unjudged; the current judgment CSV is authoritative for present status. The worksheet's `human_approved_grade` cells are blank, while the approved grades and manual approval notes are in the judgment CSV.

## Exact Phase 3 R02 top-five results

Scores are copied as stored. The scale differs by method: Urdu Only reports raw BM25 scores, while the RRF methods report fused reciprocal-rank scores. Do not compare the absolute score magnitudes across methods.

| Method | Rank | Chunk ID | Language | Score | Relevance grade |
|---|---:|---|:---:|---:|---:|
| A_Current_RRF | 1 | `en_wiki_internet_chunk_38` | en | 0.029877369007803793 | 2 |
| A_Current_RRF | 2 | `en_wiki_internet_chunk_31` | en | 0.02964254577157803 | 1 |
| A_Current_RRF | 3 | `ur_wiki_internet_chunk_11` | ur | 0.027832366018395956 | 2 |
| A_Current_RRF | 4 | `ur_wiki_internet_chunk_1` | ur | 0.027739849876072788 | 2 |
| A_Current_RRF | 5 | `ur_wiki_internet_chunk_10` | ur | 0.02743591697142083 | Unjudged |
| B_Urdu_Only | 1 | `ur_wiki_internet_chunk_11` | ur | 22.215456664635628 | 2 |
| B_Urdu_Only | 2 | `ur_wiki_computer_chunk_5` | ur | 21.56370346600382 | 0 |
| B_Urdu_Only | 3 | `ur_wiki_science_chunk_42` | ur | 20.679613823173906 | 0 |
| B_Urdu_Only | 4 | `ur_wiki_internet_chunk_10` | ur | 18.30340210952328 | Unjudged |
| B_Urdu_Only | 5 | `ur_wiki_internet_chunk_1` | ur | 18.101233473621676 | 2 |
| C_Original_Urdu_RRF | 1 | `ur_wiki_internet_chunk_11` | ur | 0.024726775956284155 | 2 |
| C_Original_Urdu_RRF | 2 | `ur_wiki_internet_chunk_1` | ur | 0.024643874643874644 | 2 |
| C_Original_Urdu_RRF | 3 | `ur_wiki_internet_chunk_10` | ur | 0.024320652173913042 | Unjudged |
| C_Original_Urdu_RRF | 4 | `ur_wiki_internet_chunk_12` | ur | 0.022086466165413533 | Unjudged |
| C_Original_Urdu_RRF | 5 | `en_wiki_internet_chunk_33` | en | 0.01639344262295082 | 2 |
| D_Weighted_RRF | 1 | `ur_wiki_internet_chunk_11` | ur | 0.014378415300546447 | 2 |
| D_Weighted_RRF | 2 | `ur_wiki_internet_chunk_10` | ur | 0.01389266304347826 | Unjudged |
| D_Weighted_RRF | 3 | `ur_wiki_internet_chunk_1` | ur | 0.013853276353276354 | 2 |
| D_Weighted_RRF | 4 | `ur_wiki_internet_chunk_12` | ur | 0.012100563909774435 | Unjudged |
| D_Weighted_RRF | 5 | `ur_wiki_computer_chunk_5` | ur | 0.012096774193548387 | 0 |

## R02 metric comparison

| Method | Precision@5 lower bound | Judged-pool Recall@5 | MRR@5 | nDCG@5 lower bound | Language compliance@5 | Judged coverage@5 | Relevant top-5 | Unjudged top-5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A_Current_RRF | 0.8000 | 0.3636 | 1.0000 | 0.7261 | 0.6000 | 0.8000 | 4 | 1 |
| B_Urdu_Only | 0.4000 | 0.1818 | 1.0000 | 0.4704 | 1.0000 | 0.8000 | 2 | 1 |
| C_Original_Urdu_RRF | 0.6000 | 0.2727 | 1.0000 | 0.6844 | 0.8000 | 0.6000 | 3 | 2 |
| D_Weighted_RRF | 0.4000 | 0.1818 | 1.0000 | 0.5087 | 1.0000 | 0.6000 | 2 | 2 |

## Relevant-document placement across methods

Ranks below are from the Phase 3 top-five result file. ?Absent? means the chunk was not in that method's top five; it does not mean the corpus lacked the chunk.

| Relevant R02 chunk (grade) | A_Current_RRF | B_Urdu_Only | C_Original_Urdu_RRF | D_Weighted_RRF |
|---|---:|---:|---:|---:|
| `en_wiki_internet_chunk_1` (2) | Absent | Absent | Absent | Absent |
| `en_wiki_internet_chunk_31` (1) | 2 | Absent | Absent | Absent |
| `en_wiki_internet_chunk_33` (2) | Absent | Absent | 5 | Absent |
| `en_wiki_internet_chunk_34` (1) | Absent | Absent | Absent | Absent |
| `en_wiki_internet_chunk_37` (2) | Absent | Absent | Absent | Absent |
| `en_wiki_internet_chunk_38` (2) | 1 | Absent | Absent | Absent |
| `en_wiki_internet_chunk_42` (1) | Absent | Absent | Absent | Absent |
| `ur_wiki_internet_chunk_1` (2) | 4 | 5 | 2 | 3 |
| `ur_wiki_internet_chunk_11` (2) | 3 | 1 | 1 | 1 |
| `ur_wiki_internet_chunk_7` (2) | Absent | Absent | Absent | Absent |
| `ur_wiki_internet_chunk_8` (2) | Absent | Absent | Absent | Absent |

Observed movement:

- `ur_wiki_internet_chunk_11` is the one judged relevant chunk common to all four top fives. It moves from rank 3 in A to rank 1 in B, C, and D.
- `ur_wiki_internet_chunk_1` (new grade 2) appears in all four top fives: rank 4 in A, 5 in B, 2 in C, and 3 in D.
- A promotes English relevant chunks `en_wiki_internet_chunk_38` (grade 2, rank 1) and `en_wiki_internet_chunk_31` (grade 1, rank 2). Neither is in B/C/D top five.
- C includes `en_wiki_internet_chunk_33` (grade 2) at rank 5; it is absent from A/B/D.
- The placement table covers all 11 judged-relevant candidates, including the seven newly approved R02 grades. Only `ur_wiki_internet_chunk_11` and `ur_wiki_internet_chunk_1` appear in all four methods' top fives.

## R02 judgment pool: relevant, irrelevant, and unjudged

### Judged relevant candidates

Current R02 grades 1 or 2:

- `en_wiki_internet_chunk_1`: grade 2 (en).
- `en_wiki_internet_chunk_31`: grade 1 (en).
- `en_wiki_internet_chunk_33`: grade 2 (en).
- `en_wiki_internet_chunk_34`: grade 1 (en).
- `en_wiki_internet_chunk_37`: grade 2 (en).
- `en_wiki_internet_chunk_38`: grade 2 (en).
- `en_wiki_internet_chunk_42`: grade 1 (en).
- `ur_wiki_internet_chunk_1`: grade 2 (ur).
- `ur_wiki_internet_chunk_11`: grade 2 (ur).
- `ur_wiki_internet_chunk_7`: grade 2 (ur).
- `ur_wiki_internet_chunk_8`: grade 2 (ur).

### Judged irrelevant candidates

Current R02 grade-0 candidates:

- `en_wiki_internet_chunk_13` (en).
- `en_wiki_internet_chunk_25` (en).
- `en_wiki_internet_chunk_49` (en).
- `en_wiki_internet_chunk_50` (en).
- `ur_wiki_computer_chunk_5` (ur).
- `ur_wiki_science_chunk_28` (ur).
- `ur_wiki_science_chunk_38` (ur).
- `ur_wiki_science_chunk_42` (ur).

### Unjudged candidates

Unjudged chunks in the four top fives are:

- `ur_wiki_internet_chunk_10`: rank 5 in A, rank 4 in B, rank 3 in C, rank 2 in D.
- `ur_wiki_internet_chunk_12`: rank 4 in C and rank 4 in D.

The 2026-12-08 coverage audit also lists these still-unjudged Internet-topic candidates for R02 review: `ur_wiki_internet_chunk_2`, `ur_wiki_internet_chunk_3`, `ur_wiki_internet_chunk_6`, `ur_wiki_internet_chunk_9`, `ur_wiki_internet_chunk_10`, `ur_wiki_internet_chunk_12`, `en_wiki_internet_chunk_2`, `en_wiki_internet_chunk_3`, `en_wiki_internet_chunk_5`, `en_wiki_internet_chunk_30`, `en_wiki_internet_chunk_35`, `en_wiki_internet_chunk_39`, `en_wiki_internet_chunk_40`, `en_wiki_internet_chunk_41`.

The audit labels these as review candidates and gives suggested grades, not approved judgments. In particular, it suggests partial relevance for `ur_wiki_internet_chunk_10` and `ur_wiki_internet_chunk_12`, but neither suggestion is a saved R02 judgment. The corpus contains many more chunks than this shortlist; absence from the judgment CSV means unjudged, not irrelevant.

## Complete canonical text for every unique R02 top-five result

The following are the complete `text` values from `all_chunks.jsonl` for the nine unique chunks returned across the four methods. Text is included once per unique chunk; the preceding result table identifies every method/rank in which it appears.

### `en_wiki_internet_chunk_38` (en; 1385 characters)

```text
to other links. the protocol suite does not explicitly specify hardware methods to transfer bits, or protocols to manage such hardware, but assumes that appropriate technology is available. examples of that technology include wi-fi, ethernet, and dsl. === internet protocol === the most prominent component of the internet model is the internet protocol. ip enables internetworking, essentially establishing the internet itself. two versions of the internet protocol exist, ipv4 and ipv6. aside from the complex array of physical connections that make up its infrastructure, the internet is facilitated by bi- or multi-lateral commercial contracts (e.g., peering agreements), and by technical specifications or protocols that describe the exchange of data over the network. ==== ip addresses ==== for locating individual computers on the network, the internet provides ip addresses. ip addresses are used by the internet infrastructure to direct internet packets to their destinations. they consist of fixed-length numbers, which are found within the packet. ip addresses are generally assigned to equipment either automatically via dynamic host configuration protocol, or are configured. domain name systems convert user-inputted domain names (e.g. "en.wikipedia.org") into ip addresses. ==== ipv4 ==== internet protocol version 4 (ipv4) defines an ip address as a 32-bit number. ipv4
```

### `en_wiki_internet_chunk_31` (en; 1409 characters)

```text
and success. the responsibility for the architectural design of the internet software systems has been assumed by the ietf. the ietf conducts standard-setting work groups, open to any individual, about the various aspects of internet architecture. the resulting contributions and standards are published as request for comments (rfc) documents on the ietf web site. the principal methods of networking that enable the internet are contained in specially designated rfcs that constitute the internet standards. other less rigorous documents are simply informative, experimental, or historical, or document the best current practices when implementing internet technologies. === icann === to maintain interoperability, the principal name spaces of the internet are administered by the internet corporation for assigned names and numbers (icann). icann is governed by an international board of directors drawn from across the internet technical, business, academic, and other non-commercial communities. the organization coordinates the assignment of unique identifiers for use on the internet, including domain names, ip addresses, application port numbers in the transport protocols, and many other parameters. globally unified name spaces are essential for maintaining the global reach of the internet. this role of icann distinguishes it as perhaps the only central coordinating body for the global internet.
```

### `ur_wiki_internet_chunk_11` (ur; 1016 characters)

```text
یا the internet corporation for assigned names and numbers جس کا اوائل کلمات icann کیا جاتا ہے، دراصل ایک ادارہ ہے جو انٹرنیٹ یا انٹرنیٹ پر ڈومین نیم، انٹرنیٹ پروٹوکول ایڈریس، پروٹوکول پورٹ اور پیرامیٹر نمبرز سمیت یو آر آئیوں میں ہم آہنگی پیدا کرتا ہے۔ انٹرنیٹ کے درست طور پر کام کرنے کے لیے ایک یکساں اور عالمی فضائے نام (نیم اسپیس) کا ہونا لازمی ہے، یعنی ہر پتے یا ہر مواد کی جگہ کا نام ایسا ہو جو کسی دوسری جگہ نا پایاجاتا ہو۔ icann کا مرکزالقیادہ (headquarter) تو کیلیفورنیا میں ہے مگر نگہداری ؛ انٹرنیٹ کے ماہرین، تجارتکار اور غیرتجارتکار حلقوں سے آنے والے مدیران (ڈائریکٹرز) کی ایک بین الاقوامی مجلس (بورڈ) کے ذریعہ کی جاتی ہے۔ ڈمین نیم کی سب سے بالائی اور اہم ترین سطح کی ملف (فائل)، منطقہ جذر (root zone) میں تبدیلیوں کی تصویب میں امریکی حکومت اہم عمل دخل رکھتی ہے، یہ فائل، ڈومین نیم سسٹم کا قلب تصور کی جاتی ہے۔ انٹرنیٹ یا انٹرنیٹ چوں کہ ایک منقسم جالکار ہے جو آپس میں جڑے ہوئے مختلف ارادی یا رضاکار شراکوں پر مشتمل ہے، لہذا مرکزی طور پر انٹرنیٹ پہ کسی حکمران یا نگراں ادارے کا تصور موجود نہیں۔ اور اس لحاظ
```

### `ur_wiki_internet_chunk_1` (ur; 1045 characters)

```text
یہ مضمون بطور خاص انٹرنیٹ کے بارے میں ہے، دیگر جالکاری تصورارت کے لیے شمارندی جالکاری اور جالبینی جالکاری کے صفحات مخصوص ہیں۔ انٹرنیٹ (انگریزی: internet)، باہم مربوط کمپیوٹر کا ایک عالمی جال (شمارندی جالکار (computer network)) ہے جو عوامی یا اجتماعی سطح پر ہر کسی کے لیے قابل دسترس و رسائی ہے۔ کمپیوٹر کا یہ جال یا نظام جالبینی دستور (internet protocol) کا استعمال کرتے ہوئے رزمی بدیل (packet switching) کے ذریعہ سے مواد (data) کو منتقل یا ارسال کرتا ہے۔ انٹرنیٹ اصل میں خود لاتعداد چھوٹے چھوٹے جالاتکار کا مجموعہ ہے جو علاقائی سطح پر پائے جاتے ہیں اور اس طرح یہ تمام یکجا ہو کر مختلف معلومات اور خدمات فراہم کرتے ہیں مثلا برقی خط، آنلائن گفتگو (online chatting)، فائلوں کا تبادلہ و منتقلی، آپس میں مربوط ویب کے صفحات اور ایک عالمی دستاویزات کا نظام یعنی ورلڈ وائڈ ویب ۔ == انٹرنیٹ اور حبالہ == یہ بات قابل توجہ ہے کہ عام سمجھ کے برعکس، انٹرنیٹ اور حبالہ یا ویب (web) آپس میں مترادف یا ہم معنی نہیں : انٹرنیٹ دراصل آپس میں موبوط شمارندی جالاتکار کا ایک مجموعہ ہے جن کو تانبے کی تاروں، بصری ریشوں (optical fibers) اور لاسلکی یعنی بے تار رابطوں یا
```

### `ur_wiki_internet_chunk_10` (ur; 984 characters)

```text
اس کی ساخت کی تجزیہ کاری کئی انداز میں کی جاتی رہی ہے۔ مثال کے طور پر، یہ تجزیہ کیا گیا ہے کہ انٹرنیٹ ip راؤٹنگ کی ترکیب اورورلڈ وائڈ ویب کے ہائپرٹیکسٹ لنکس دراصل اسکیل فری نیٹ ورکس ہیں۔ کاروباری شبکے، انٹرنیٹ ایکسچینج پوائنٹس کے ذریعہ مربوط ہوتے ہیں اور تحقیقی و علمی شراکوں میں بڑے ذیلی شراکوں کے ساتھ مربوط ہونے کا رجحان پایا جاتا ہے۔ مثلا geant gloriad internet2 janet اگر ایک شبکی تخطیطی شکل کے طور پر ظاہر کیا جائے تو انٹرنیٹ کو ایک بادل سے تشبیہ دی جاتی ہے، بادل کو سروس پرووائڈر تصور کیا جاتا ہے اور اس میں مختلف نیٹ ورکس یا تو داخل ہو رہے ہوتے ہیں (یعنی مواد اس میں آ رہا ہوتا ہے) یا پھر اس سے خارج ہو رہے ہوتے ہیں (یعنی مواد اس سروس پرووائڈر سے ارسال کیا جا رہا ہوتا ہے) === شبکی جمیعت برائے متعین اسم و اعداد === شبکی جمیعت برائے متعین اسم و اعداد یا the internet corporation for assigned names and numbers جس کا اوائل کلمات icann کیا جاتا ہے، دراصل ایک ادارہ ہے جو انٹرنیٹ یا انٹرنیٹ پر ڈومین نیم، انٹرنیٹ پروٹوکول ایڈریس، پروٹوکول پورٹ اور پیرامیٹر نمبرز سمیت یو آر آئیوں
```

### `ur_wiki_computer_chunk_5` (ur; 970 characters)

```text
یہ اصطلاح ایک ایسے آلہ (انگریزی: machine) کے لیے اختیار کی جاتی ہے جو معلومات کو اپنے اندر داخل کرنے کے بعد، ایک مقرر شدہ حکمت عملی کے مطابق انکا تجزیہ کر سکتا ہو۔ یعنی اس کا مطلب دوسرے الفاظ میں یہ ہوا کہ عموما کمپیوٹر بذات خود کچھ نہیں کرسکتا، بلکہ اسے بتانا اور سمجھانا پڑتا ہے کہ وہ ہماری بہم پہنچائی گئی معلومات اور ہدایات پر کیا اور کیسے کام کرے۔ کمپیوٹر ہماری جانب سے بہم پہنچائی گئی معلومات کو اکھٹا کرتا ہے، انھیں ذخیرہ کرتا ہے اور آپس میں مربوط و ہم بستہ (انگریزی: correlate) کرتا ہے۔ حسابگر اور کمپیوٹر میں اہم ترین فرق یہ ہے کہ کمپیوٹر پیچیدہ کمپیوٹر پروگرام کو اپنے اندر ذخیرہ کر سکتا ہے اور اسی خصوصیت کے باعث انسان کی مدد کے بغیر منطقی تجزیات (logical analysis) انجام دینے کی اہلیت کا حامل ہوتا ہے۔ کمپیوٹر وں نے کمپیوٹروں کے مانیٹر، کی بورڈ اور کیس کے تصور کو یکسر بدل دیا ہے۔ اگر اوپر کے بیان کو مختصر بیان کرکہ لب لباب پیش کرنے کی کوشش کی جائے تو کمپیوٹر کی دو اہم خصوصیات یوں بیان کی جا سکتی ہیں کہ یہ مخصوص انداز و ترتیب میں بہم پہنچائی گئی ہدایات یا
```

### `ur_wiki_science_chunk_42` (ur; 994 characters)

```text
طریقہ ہے جس کا حوالہ اکثر "تخلیقی سائنس" جیسی متنازع تحریکات کے خلاف سائنسی ارتبابیت کی بحثوں میں دیا جاتا ہے۔ فطرت پرستوں کا موقف ہے کہ فطرت اور مافوق الفطرت کے درمیان فرق کیا جانا چاہیے اور کہ سائنس کو فطری وضاحتوں تک محدود رہنا چاہیے۔ طریقیاتی فطرت پرستی کا موقف ہے کہ سائنس کو تجربی مطالعے اور انفرادی تصدیق سے سخت وابستگی کی ضرورت ہے۔ فلسفۂ سائنس کے لیے ایک سوال یہ ہے کہ سائنسی ثبوت اور نظریات کس طرح فیصلوں کا باعث بن سکتے ہیں۔ جس طرح سے 'ہے-ہونا چاہیے' کا مسئلہ واضح کرتا ہے، محض حقائق ہمیں یہ نہیں بتا سکتے ہیں کہ ہمیں کیا کرنا چاہیے۔ یہ "قدر کی بھرپوری" کے کلیدی تصور سے تعلق رکھتا ہے: سائنسی دریافتوں کی بنیاد پر کیے جانے والے انتخابات کا انحصار اقدار پر کیسے ہوتا ہے۔ == کمیونٹی == سائنسی کمیونٹی تعامل کرنے والے سائنس دانوں کا ایک مربوط سلسلہ ہے جو سائنسی تحقیق کرتے ہیں۔ یہ کمیونٹی سائنسی شعبہ جات میں کام کرنے والے چھوٹے گروہوں پر مشتمل ہے۔ ہم رتبہ جائزہ لینے سے، مجلات اور کانفرنسوں میں بحث و گفتگو کے ذریعے، سائنس دان نتائج کی تشریح کرتے ہوئے غیر جانب داری اور تحقیقی طریقۂ کار
```

### `ur_wiki_internet_chunk_12` (ur; 901 characters)

```text
انٹرنیٹ یا انٹرنیٹ چوں کہ ایک منقسم جالکار ہے جو آپس میں جڑے ہوئے مختلف ارادی یا رضاکار شراکوں پر مشتمل ہے، لہذا مرکزی طور پر انٹرنیٹ پہ کسی حکمران یا نگراں ادارے کا تصور موجود نہیں۔ اور اس لحاظ سے اگر دیکھا جائے تو صرف icann ہی وہ واحد ادارہ ہے جس کو عالمی انٹرنیٹ پر ایک مرکزی عمل دخل رکھنے والا ادارہ کہا جا سکتا ہے، مگر اس کا اختیار شبکی نظام کے صرف ڈومین نیم، انٹرنیٹ پروٹوکول ایڈریس، پروٹوکول پورٹ اور پیرامیٹر نمبرز تک ہی ہے۔ 16 نومبر 2005 کو ورلڈ سمٹ آن دی انفارمیشن سوسائیٹی نے تیونس میں انٹرنیٹ سے متعلق معاملات پر گفت وشنید کی خاطر ایک شبکی نگرانی دیوانخانہ (internet governance forum) تشکیل دیا۔ === ورلڈ وائڈ ویب (world wide web) === اصل مقالہ: ورلڈ وائڈ ویب کلیدی تختے کے راستے، گوگل اور یاہو جیسے محرکۂ تلاش (سرچ انجن) استعمال کرتے ہوئے تلاش انٹرنیٹ نے لاتعداد افراد کو بہ یک لخت معلومات کے عظیم ذخیرے تک پہنچا دیا ہے جو وہ اپنے شمارندے کے سامنے پیٹھے آن لائن (آن لائن) حاصل کرسکتے ہیں۔
```

### `en_wiki_internet_chunk_33` (en; 1380 characters)

```text
america and the caribbean the réseaux ip européens – network coordination centre (ripe ncc) for europe, the middle east, and central asia === other groups === the internet society (isoc) was founded in 1992 with a mission to "assure the open development, evolution and use of the internet for the benefit of all people throughout the world". its members include individuals as well as corporations, organizations, governments, and universities. among other activities isoc provides an administrative home for a number of less formally organized groups that are involved in developing and managing the internet, including: the internet engineering task force (ietf), internet architecture board (iab), internet engineering steering group (iesg), internet research task force (irtf), and internet research steering group (irsg). on 16 november 2005, the united nations-sponsored world summit on the information society in tunis established the internet governance forum (igf) to discuss internet-related issues. == infrastructure == the communications infrastructure of the internet consists of its hardware components and a system of software layers that control various aspects of the architecture. as with any computer network, the internet physically consists of routers, media (such as cabling and radio links), repeaters, and modems. however, as an example of internetworking,
```

## Why Urdu Only scores lower than Current RRF on R02

### Observed facts

- A has four judged relevant top-five results: grades `[2, 1, 2, 2]` at ranks 1-4, plus one unjudged chunk at rank 5. Its precision is 4/5 = 0.8 and judged-pool recall is 4/11 = 0.3636.
- B has two judged relevant results: grade 2 at ranks 1 and 5; two judged irrelevant results at ranks 2 and 3; and one unjudged result at rank 4. Its precision is 2/5 = 0.4 and judged-pool recall is 2/11 = 0.1818.
- B promotes `ur_wiki_internet_chunk_11` to rank 1, but demotes `ur_wiki_internet_chunk_1` from A rank 4 to rank 5. Its rank 2 `ur_wiki_computer_chunk_5` and rank 3 `ur_wiki_science_chunk_42` are both explicitly judged grade 0 for R02.
- A retrieves two additional relevant passages in the top five: `en_wiki_internet_chunk_38` and `en_wiki_internet_chunk_31`. These are absent from B's top five. This accounts for A's two-result net advantage in judged relevant top-five count over B.
- Both A and B have one unjudged top-five result (`ur_wiki_internet_chunk_10`), so their coverage is the same at 4/5. MRR is also the same at 1.0 because each places a relevant grade-positive chunk at rank 1.
- nDCG is lower for B (0.4704 vs 0.7261) because B places judged grade-0 chunks at ranks 2 and 3 and its second grade-2 result is at rank 5, while A places grade-positive chunks at ranks 1-4.

### Retrieval mechanism and supported diagnosis

The Phase 3 runner uses the same query variants from `BM25Search`: original Roman Urdu, English-normalized, and Urdu-script-normalized forms when distinct. For this query, the normalizer dictionaries contain mappings for `kya`, `hai`, `aur`, `kaise`, `kaam`, `karta`, and `internet`; source inspection shows the Urdu mapping covers the query words in Urdu script and the English mapping converts its Roman Urdu vocabulary. B_Urdu_Only ranks only the Urdu-script variant. C fuses the original query with the Urdu variant; D uses those two rankings with 0.25 and 0.75 weights; A fuses all generated variants. These method definitions are visible in the Phase 3 runner and do not use judgments to rank candidates.

The evidence points to a **combination of candidate selection and ranking**, with a likely query-representation interaction; it does not establish a defect in the normalizer itself:

1. **Candidate selection:** B uses only the Urdu-script variant, so the English chunks that are relevant and retrieved by A (`en_wiki_internet_chunk_38` and `en_wiki_internet_chunk_31`) do not enter B's top five. The Urdu-only candidate set also includes judged off-topic computer/science chunks.
2. **Ranking:** Within B's returned five, the irrelevant `ur_wiki_computer_chunk_5` and `ur_wiki_science_chunk_42` outrank relevant Internet content. The canonical text and saved judgments support that they are false positives for this query. Conversely, B ranks relevant `ur_wiki_internet_chunk_11` first, so Urdu-only retrieval is not uniformly poor.
3. **Corpus content:** The top-five corpus texts show that relevant evidence exists in both languages. The best A-only English candidates explain a real benefit from retaining English-query evidence; the corpus also has many unjudged Internet chunks, including `ur_wiki_internet_chunk_10` and `ur_wiki_internet_chunk_12`, which make metric interpretation incomplete.
4. **Normalization:** The mapping coverage argues against an obvious missing-token mapping as the sole cause. But the artifacts do not include the exact normalized query strings, per-variant BM25 ranks/scores for every candidate, or token-level match explanations. Therefore they cannot rule out that the produced Urdu or English forms emphasize terms that favor the wrong chunks. This remains a hypothesis requiring direct variant diagnostics.

Absolute scores do not resolve this diagnosis: B scores are raw BM25 values, while A/C/D values are RRF scores and use different fusion inputs.

## Is an automatic fallback rule supported?

No reliable automatic fallback rule is supported by the existing evidence. R02 is one Roman Urdu example where Urdu-only loses to A on precision, judged-pool recall, and nDCG; the other four Roman Urdu queries in the same Phase 3 metrics generally favor B/C/D over A on those measures. The three non-Roman Urdu/English/Cross-lingual categories show identical per-query metric values across methods. That is too small and uneven a sample to derive a robust trigger from a term, language, or score threshold. A rule chosen just to repair R02 would be query-specific overfitting. In addition, the relevant/irrelevant judgments are incomplete for retrieved candidates, and production queries will not arrive with relevance grades that could directly select a method.

## Targeted tests for this failure case

1. **Variant-generation regression:** For R02 and controlled spelling variants, capture the exact original, English, and Urdu query strings and token lists. Assert that all key concepts (`internet`, `what/how`, `work`, and their Urdu equivalents) survive in the intended variants.
2. **Per-variant candidate diagnostic:** For the 19 judged R02 candidates and the returned top-five chunks, record each variant's raw BM25 rank and score before fusion. Compare which variant retrieves `en_wiki_internet_chunk_38`, `en_wiki_internet_chunk_31`, `ur_wiki_internet_chunk_11`, `ur_wiki_internet_chunk_1`, `ur_wiki_computer_chunk_5`, and `ur_wiki_science_chunk_42`.
3. **Fusion ablation:** Reproduce the R02 list under original-only, English-normalized-only, Urdu-only, original+Urdu, and all-variant fusion. Keep ranking independent of judgments; use grades only after candidate lists are fixed.
4. **Candidate-depth sensitivity:** Inspect top 10/20 per variant to determine whether relevant English chunks are absent from the Urdu candidate list or merely below top five, and whether off-topic Urdu chunks enter high in rank. Report candidate recall separately from fused rank quality.
5. **Judgment-coverage sensitivity:** Obtain human judgments for currently unjudged retrieved candidates `ur_wiki_internet_chunk_10` and `ur_wiki_internet_chunk_12`, plus other candidates surfaced by the per-variant diagnostic, before treating their gains as zero. Preserve current grades and record any new review separately.
6. **Small matched query set:** Evaluate the same method variants on a larger, balanced Roman Urdu set containing other ?what/how does X work?? queries and spelling variants. Report per-query paired differences and category-level results; do not choose a fallback using R02 alone.
7. **Language and relevance objectives:** Keep target-language compliance separate from relevance. For R02 the benchmark expects Urdu; A has 0.6 compliance, B has 1.0. Verify whether the product objective requires Urdu-only answers or whether relevant English passages are acceptable when they improve relevance.

## Evidence boundaries

- Saved grades and reviewer notes in the current judgment CSV are treated as the only human judgments. Audit suggested grades are not used as labels.
- All nine complete chunk texts above are copied from the canonical corpus; the audit's excerpts are not substituted for them.
- This investigation diagnoses the observed Phase 3 lists. It does not establish behavior on new queries, unseen language variants, or other corpus snapshots.
- No source or data files were modified, and Phase 3 was not rerun.
