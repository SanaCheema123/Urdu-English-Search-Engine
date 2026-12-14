# R02 Judgment-Coverage Audit

Read-only review of the requested benchmark, Phase 2 judgments, expanded error-analysis report, and canonical chunk corpus. No suggested grade below is an approved human judgment. No judgment file was changed.

## Query

- Query ID: **R02**
- Query: **internet kya hai aur kaise kaam karta hai**
- Query language: **Roman Urdu**
- Expected target language: **ur**
- Benchmark row status: `NOT_EVALUATED`

## Existing R02 judgments

Found **12** existing R02 judgment rows. All are shown with their saved grade and review status; these values are unchanged.

| Chunk ID | Title | Language | Existing grade | Status | Existing reviewer note |
|---|---|---|---:|---|---|
| `en_wiki_internet_chunk_13` | Internet | en | 0 | REVIEWED | Discusses internet users and social impact, not the internet's definition or operation. |
| `en_wiki_internet_chunk_31` | Internet | en | 1 | REVIEWED | Discusses internet architecture and standards, but gives limited explanation of how the internet works. |
| `en_wiki_internet_chunk_33` | Internet | en | 2 | REVIEWED | Explains internet infrastructure, including routers, transmission media and software layers. |
| `en_wiki_internet_chunk_38` | Internet | en | 2 | REVIEWED | Explains IP, data packets, IP addresses and how internet traffic is directed. |
| `en_wiki_internet_chunk_50` | Internet | en | 0 | REVIEWED | Contains mainly references and external links, not substantive explanatory content. |
| `ur_wiki_computer_chunk_5` | کمپیوٹر | ur | 0 | REVIEWED | Explains computer operation rather than the internet. |
| `ur_wiki_internet_chunk_11` | انٹرنیٹ | ur | 2 | REVIEWED | Explains internet naming, DNS, IP addresses and the global naming system. |
| `ur_wiki_science_chunk_28` | سائنس | ur | 0 | REVIEWED | Discusses scientific history and energy, unrelated to the internet. |
| `ur_wiki_science_chunk_38` | سائنس | ur | 0 | REVIEWED | Discusses philosophy of science, unrelated to the internet. |
| `ur_wiki_science_chunk_42` | سائنس | ur | 0 | REVIEWED | Discusses scientific methodology and the scientific community, unrelated to the internet. |
| `en_wiki_internet_chunk_25` | Internet | en | 0 | REVIEWED | User-approved proposed judgment: Advertising and politics; not an explanation of internet working. |
| `en_wiki_internet_chunk_49` | Internet | en | 0 | REVIEWED | User-approved proposed judgment: References and further reading; no useful answer. |

## Direct definition chunk cited in the expanded report

- Chunk ID: `ur_wiki_internet_chunk_1`
- Title: انٹرنیٹ (ur)
- Existing R02 judgment: **none; unjudged**
- Corpus position: `internet`, chunk index 0, 200 words.

Full saved chunk text (it ends at the chunk boundary):

<blockquote dir="auto">
یہ مضمون بطور خاص انٹرنیٹ کے بارے میں ہے، دیگر جالکاری تصورارت کے لیے شمارندی جالکاری اور جالبینی جالکاری کے صفحات مخصوص ہیں۔ انٹرنیٹ (انگریزی: internet)، باہم مربوط کمپیوٹر کا ایک عالمی جال (شمارندی جالکار (computer network)) ہے جو عوامی یا اجتماعی سطح پر ہر کسی کے لیے قابل دسترس و رسائی ہے۔ کمپیوٹر کا یہ جال یا نظام جالبینی دستور (internet protocol) کا استعمال کرتے ہوئے رزمی بدیل (packet switching) کے ذریعہ سے مواد (data) کو منتقل یا ارسال کرتا ہے۔ انٹرنیٹ اصل میں خود لاتعداد چھوٹے چھوٹے جالاتکار کا مجموعہ ہے جو علاقائی سطح پر پائے جاتے ہیں اور اس طرح یہ تمام یکجا ہو کر مختلف معلومات اور خدمات فراہم کرتے ہیں مثلا برقی خط، آنلائن گفتگو (online chatting)، فائلوں کا تبادلہ و منتقلی، آپس میں مربوط ویب کے صفحات اور ایک عالمی دستاویزات کا نظام یعنی ورلڈ وائڈ ویب ۔ == انٹرنیٹ اور حبالہ == یہ بات قابل توجہ ہے کہ عام سمجھ کے برعکس، انٹرنیٹ اور حبالہ یا ویب (web) آپس میں مترادف یا ہم معنی نہیں : انٹرنیٹ دراصل آپس میں موبوط شمارندی جالاتکار کا ایک مجموعہ ہے جن کو تانبے کی تاروں، بصری ریشوں (optical fibers) اور لاسلکی یعنی بے تار رابطوں یا
</blockquote>

Comparison to the query: it directly states that the Internet is a global network of interconnected computers, says IP and packet switching carry data, and describes the Internet as a set of smaller networks. That is strong evidence for both ?what is the Internet?? and ?how does it work??. The chunk is in Urdu, matching the expected target language. **Suggested grade 2 (recommendation only).**

## Corpus search and candidate selection

The canonical corpus contains 805 chunks. The topical Internet article contains 63 chunks (50 English and 13 Urdu). Of these, 8 already have an R02 judgment; the candidate table lists potentially responsive Internet chunks without an R02 judgment. I also screened the remaining corpus text for Internet/network/protocol/packet concepts; no additional non-Internet-topic chunk appeared clearly responsive on inspection.

Suggested grades are triage recommendations: **2** = directly answers a substantial part of the question; **1** = useful but partial/background; **0** = likely irrelevant. Human reviewers should assess candidates before any judgment file is updated. Unreviewed does not mean irrelevant.

## Candidate review table

| Chunk ID | Title | Language | Text excerpt | Existing R02 judgment status | Suggested grade (recommendation) | Rationale |
|---|---|---|---|---|---:|---|
| `ur_wiki_internet_chunk_1` | انٹرنیٹ | ur | یہ مضمون بطور خاص انٹرنیٹ کے بارے میں ہے، دیگر جالکاری تصورارت کے لیے شمارندی جالکاری اور جالبینی جالکاری کے صفحات مخصوص ہیں۔ انٹرنیٹ (انگریزی: internet)، باہم مربوط کمپیوٹر کا ایک عالمی جال (شمارندی جالکار (computer network)) ہے جو عوامی یا اجتماعی سطح پر ہر کسی کے لیے قابل دسترس و... | No R02 row; unjudged | **2 ? suggested only** | Directly defines the Internet as interconnected networks and explains IP/packet switching. |
| `ur_wiki_internet_chunk_2` | انٹرنیٹ | ur | اور حبالہ یا ویب (web) آپس میں مترادف یا ہم معنی نہیں : انٹرنیٹ دراصل آپس میں موبوط شمارندی جالاتکار کا ایک مجموعہ ہے جن کو تانبے کی تاروں، بصری ریشوں (optical fibers) اور لاسلکی یعنی بے تار رابطوں یا اتصالوں سے آپس میں جوڑا جاتا ہے ؛ جبکہ حبالہ دراصل آپس میں مربوط دستاویزات کا ایک... | No R02 row; unjudged | **2 ? suggested only** | Explains that the Internet is a network of networks, distinguishes it from the web, and mentions wired/wireless links. |
| `ur_wiki_internet_chunk_3` | انٹرنیٹ | ur | تحقیق کے لیے ایک انفارمیشن پروسیسنگ ٹیکنالوجی آفس (ipto) تخلیق کیا، جس نے پہلی بار ملک بھر میں پھیلے ہوئے ارسالوں کو ایک مشترک نظام میں مربوط کیا۔ j.c.r. licklider کو ipto کی راہنمائی کے لیے منتخب کیا گیا جس نے ایک عالمی نظام نیٹ ورکی (نیٹ ورکنگ) کی ضرورت کو محسوس کیا۔ لکلائڈر نے... | No R02 row; unjudged | **1 ? suggested only** | Provides Internet development history and mentions technical protocol standardization; less direct for present-day operation. |
| `ur_wiki_internet_chunk_6` | انٹرنیٹ | ur | اپنے اندر سمو چکا تھا۔ چند ایک (مثلا fidonet) ہی ایسے تھے جو اپنا وجود الگ برقرار رکھے ہوئے تھے۔ انٹرنیٹ کی اس شاندار افزائش کی وجوہات، کسی مرکزی نگرانی کا نہ ہونا اور انٹرنیٹ پروٹوکولز کی غیر ملکیت (non-proprietary) بیان کی جاتی ہے۔ == آج کا انٹرنیٹ == انٹرنیٹ کو بنانے والی تحتی ساخت... | No R02 row; unjudged | **1 ? suggested only** | Describes Internet infrastructure, agreements, and technical standards for data exchange. |
| `ur_wiki_internet_chunk_7` | انٹرنیٹ | ur | جاتا ہے کے تین درجات ہیں : سب سے پہلا درجہ یا سطح ip کا ہے جو ان گراف مواد یا رزموں کا تعین کرتی ہے جو مواد کے قطعات (blocks) کو ایک عقدہ سے دوسرے عقدہ تک منتقل کرتے ہیں۔ آج کے شبکوں کی اکثریت ip دستور کا متن چہارم (ipv4) استعمال کرتی ہے۔ گو ipv6 کا بھی معیار مقرر ہو چکا ہے مگر ابھی تک... | No R02 row; unjudged | **2 ? suggested only** | Explains IP packet movement and TCP/UDP transport behavior. |
| `ur_wiki_internet_chunk_8` | انٹرنیٹ | ur | تعین کرتا ہے جو رابطہ کے دونوں سروں پر موجود کارگزار (applications) یعنی سوفٹ ویئر سمجھتے ہیں۔ پرانے ابلاغی نظامات کے برعکس انٹرنیٹ پروٹوکول سوٹ کو اس انداز میں بنایا گیا ہے کہ یہ استعمال کیے جانے والے جسمانی واسطے سے بے نیاز ہے اور ہر وہ ابلاغی جالکار (سلکی یا لاسلکی) جو دو طرفہ رقمی... | No R02 row; unjudged | **2 ? suggested only** | Explains protocol layers and how packets travel across wired/wireless networks. |
| `ur_wiki_internet_chunk_9` | انٹرنیٹ | ur | ہے یعنی یہ انجمنیں ایسی دستاویزات بناتی ہیں جو جن کو، ڈاکیومنٹس فار کمینٹس (rfcs) دستاویزات کہا جاتا ہے۔ ان میں سے جو مناسب ہوں ان کو ietf انٹرنیٹ اسٹینڈرڈ کا درجہ دے دیتی ہے۔ دستور شبکی حزمہ میں چند انتہائی کثرت سے استعمال کیے جانے والے نفاذی دستورں میں، نظام اسم ساحہ، pop3، imap,... | No R02 row; unjudged | **1 ? suggested only** | Lists standards and network protocols, but offers limited explanation of their operation. |
| `ur_wiki_internet_chunk_10` | انٹرنیٹ | ur | اس کی ساخت کی تجزیہ کاری کئی انداز میں کی جاتی رہی ہے۔ مثال کے طور پر، یہ تجزیہ کیا گیا ہے کہ انٹرنیٹ ip راؤٹنگ کی ترکیب اورورلڈ وائڈ ویب کے ہائپرٹیکسٹ لنکس دراصل اسکیل فری نیٹ ورکس ہیں۔ کاروباری شبکے، انٹرنیٹ ایکسچینج پوائنٹس کے ذریعہ مربوط ہوتے ہیں اور تحقیقی و علمی شراکوں میں بڑے... | No R02 row; unjudged | **1 ? suggested only** | Explains routing/network topology and provider interconnection, a partial explanation. |
| `ur_wiki_internet_chunk_12` | انٹرنیٹ | ur | انٹرنیٹ یا انٹرنیٹ چوں کہ ایک منقسم جالکار ہے جو آپس میں جڑے ہوئے مختلف ارادی یا رضاکار شراکوں پر مشتمل ہے، لہذا مرکزی طور پر انٹرنیٹ پہ کسی حکمران یا نگراں ادارے کا تصور موجود نہیں۔ اور اس لحاظ سے اگر دیکھا جائے تو صرف icann ہی وہ واحد ادارہ ہے جس کو عالمی انٹرنیٹ پر ایک مرکزی عمل دخل... | No R02 row; unjudged | **1 ? suggested only** | Mostly discusses decentralized governance and ICANN authority rather than data transfer. |
| `en_wiki_internet_chunk_1` | Internet | en | the internet (or internet) is the global system of interconnected computer networks that uses the internet protocol suite (tcp/ip) to communicate between networks and devices. it is a network of networks that comprises private, public, academic, business, and government networks of... | No R02 row; unjudged | **2 ? suggested only** | Direct definition: interconnected computer networks using TCP/IP; includes networking technologies and services. |
| `en_wiki_internet_chunk_2` | Internet | en | industries, enabling firms to extend brick and mortar presences to serve larger markets. business-to-business and financial services on the internet affect supply chains across entire industries. the origins of the internet date back to research that enabled the time-sharing of... | No R02 row; unjudged | **1 ? suggested only** | Mentions packet switching and communication protocols, but in a historical/origin context. |
| `en_wiki_internet_chunk_3` | Internet | en | organization, the internet corporation for assigned names and numbers (icann). the technical underpinning and standardization of the core protocols is an activity of the non-profit internet engineering task force (ietf). == terminology == the word internetted was used as early as 1849,... | No R02 row; unjudged | **1 ? suggested only** | Mentions protocol standardization and Internet terminology/history; only partly answers how it works. |
| `en_wiki_internet_chunk_5` | Internet | en | one of the fundamental internet technologies, started in the work of paul baran at rand in the early 1960s and, independently, donald davies at the united kingdom's national physical laboratory (npl) in 1965. after the symposium on operating systems principles in 1967, packet switching... | No R02 row; unjudged | **1 ? suggested only** | Describes packet switching and early network interconnection historically. |
| `en_wiki_internet_chunk_30` | Internet | en | may be obscured by encryption, and money may change hands for access to the file. the price can be paid by the remote charging of funds from, for example, a credit card whose details are also passed—usually fully encrypted—across the internet. the origin and authenticity of the file... | No R02 row; unjudged | **1 ? suggested only** | Describes autonomous interconnected networks and protocol governance, but not the data path. |
| `en_wiki_internet_chunk_34` | Internet | en | and a system of software layers that control various aspects of the architecture. as with any computer network, the internet physically consists of routers, media (such as cabling and radio links), repeaters, and modems. however, as an example of internetworking, many of the network... | No R02 row; unjudged | **2 ? suggested only** | Explains physical components (routers/media) and packets guided by IP routers. |
| `en_wiki_internet_chunk_35` | Internet | en | also engage in peering. end-users who only access the internet when needed to perform a function or obtain information, represent the bottom of the routing hierarchy. an isp may use a single upstream provider for connectivity, or implement multihoming to achieve redundancy and load... | No R02 row; unjudged | **2 ? suggested only** | Explains ISP routing hierarchy, upstream connectivity, peering, and Internet exchange points. |
| `en_wiki_internet_chunk_37` | Internet | en | browser operates in a client–server application model and exchanges information with the hypertext transfer protocol (http) and an application-germane data structure, such as the hypertext markup language (html). below this top layer, the transport layer connects applications on... | No R02 row; unjudged | **2 ? suggested only** | Explains client/server, transport protocols, and inter-network traffic exchange. |
| `en_wiki_internet_chunk_39` | Internet | en | equipment either automatically via dynamic host configuration protocol, or are configured. domain name systems convert user-inputted domain names (e.g. "en.wikipedia.org") into ip addresses. ==== ipv4 ==== internet protocol version 4 (ipv4) defines an ip address as a 32-bit number.... | No R02 row; unjudged | **1 ? suggested only** | Explains DNS address conversion and IPv4 addressing; useful component-level context. |
| `en_wiki_internet_chunk_40` | Internet | en | the mid-2000s and is currently in growing deployment around the world, since internet address registries began to urge all resource managers to plan rapid adoption and conversion. by design, ipv6 is not directly interoperable with ipv4. instead, it establishes a parallel version of the... | No R02 row; unjudged | **1 ? suggested only** | Explains IPv6 coexistence/translation; technical but only one part of Internet operation. |
| `en_wiki_internet_chunk_41` | Internet | en | the routing prefix may be expressed in classless inter-domain routing (cidr) notation written as the first address of a network, followed by a slash character (/), and ending with the bit-length of the prefix. for example, 198.51.100.0/24 is the prefix of the internet protocol version... | No R02 row; unjudged | **1 ? suggested only** | Focuses on CIDR/IP network addressing, a narrow technical aspect. |
| `en_wiki_internet_chunk_42` | Internet | en | computers and routers use routing tables in their operating system to forward ip packets to reach a node on a different subnetwork. routing tables are maintained by manual configuration or automatically by routing protocols. end-nodes typically use a default route that points toward an... | No R02 row; unjudged | **2 ? suggested only** | Explains routing tables, IP packet forwarding, default routes, ISPs, and BGP. |

### Review priority

- **Highest priority:** `ur_wiki_internet_chunk_1` (the direct definition/packet-switching explanation), `en_wiki_internet_chunk_1` (parallel English definition), `ur_wiki_internet_chunk_7` and `ur_wiki_internet_chunk_8` (protocol stack/packet movement), and `en_wiki_internet_chunk_34`, `en_wiki_internet_chunk_37`, `en_wiki_internet_chunk_42` (routers, transport, and routing).
- **Next priority:** `ur_wiki_internet_chunk_2`, `ur_wiki_internet_chunk_6`, `ur_wiki_internet_chunk_10`, and `en_wiki_internet_chunk_35` for network composition and interconnection.
- The remaining grade-1 recommendations provide narrower protocol, addressing, history, or governance context and can be reviewed after the direct explanatory chunks.

## Conclusion

R02 currently has 12 reviewed chunks, including several relevant English Internet passages and one relevant Urdu passage, but the direct Urdu definition chunk `ur_wiki_internet_chunk_1` is unjudged. The corpus contains multiple other unjudged passages that directly explain protocols, packet transfer, routing, and network interconnection. Review the candidates before drawing conclusions from R02 judged-pool coverage; all proposed grades remain recommendations only.
