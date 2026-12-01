# Báo cáo Lab Day 17 — Agent Knowledge Base

**Phạm Trấn Quốc** · **MSSV 2A202604113** · **Provider:** `codex-cli` · **Strong và fast:** `gpt-6.2-sol`.

## 0. Đọc repo

Sáu hệ thống dùng cùng câu hỏi và model strong. Năm hệ RAG dùng chung prompt sinh đáp án, còn closed-book có prompt riêng và không truy hồi. Usage được đếm riêng theo thread của mỗi câu và `llm.imap` cộng usage worker về thread gọi. Benchmark tách chi phí judge khỏi chi phí trả lời. `gold_pages` và `expected` chỉ đi vào khâu đánh giá.

Trang `graph-nexus-features-pdf-export` có `section=features`, `next=graph-nexus-features-right-to-left-text`, danh sách `links` và symbol `Chart.export`. Graph tạo cạnh `NEXT`, `LINKS_TO`, `MENTIONS` từ metadata. Agent có thể liệt kê `links` và `next`. `prev` được lưu trong corpus.

Trong 25 câu có 13 single-hop, 4 multi-hop, 3 cross-component, 2 aggregation, 1 conflict và 2 unanswerable. Dự đoán trước khi xem điểm benchmark là flat dễ hụt ở cross-component và multi-hop do các trang khác nhau phải cạnh tranh cho sáu vị trí, và ở conflict nếu chỉ lấy được tài liệu của một phía. Cặp bootstrap đã chọn là hybrid − flat, 1.000 mẫu ghép cặp, seed 17.

## 1. Khám phá corpus

| Section | Trang | Section | Trang |
|---|---:|---|---:|
| about | 5 | basics | 8 |
| best-practices | 7 | examples | 13 |
| features | 12 | graph-nexus | 3 |
| installing | 10 | integrations | 6 |
| site | 1 | timeline-js | 24 |
| timeline-react | 21 | **Tổng** | **110** |

Theo số ký tự Markdown sau front matter, ngắn nhất là `examples-teammessages` (105) và dài nhất là `graph-nexus-timeline-js-api` (41.246). Các symbol xuất hiện trên nhiều trang nhất là `Chart.load` (12), `Chart.layout` (10) và `Chart.foreground` (8).

Shingle 5 từ với Jaccard ≥ 0,5 cho 16 cặp khác section và ánh xạ 16 trang về trang chuẩn. Hai trang `graph-nexus-timeline-js-entities` và `graph-nexus-timeline-react-entities` có Jaccard 0,853. Cả hai dùng gần như cùng ví dụ Entity Styling, nên trả nhiều chunk từ hai bản có thể chiếm chỗ của nguồn bổ sung. Với q09, hành vi khi chuyển map mode nằm trong `graph-nexus-basics-map-mode`, còn trạng thái combo được mô tả trong `graph-nexus-basics-combos`.

## 2. Chunking, BM25, flat RAG

Đo BM25 offline với top-6 chunk cho từng chiến lược. Ô số là số trang gold duy nhất tìm thấy trên tổng số gold.

| Câu | Gold slug, lược tiền tố `graph-nexus-` | Fixed | Heading |
|---|---|---:|---:|
| q01 | `integrations-webgl` | 1/1 | 1/1 |
| q06 | `features-self-links`, `features-graph-centrality` | 2/2 | 2/2 |
| q09 | `basics-map-mode`, `basics-combos` | 1/2 | 1/2 |
| q11 | `features-pdf-export`, `about-security`, `integrations-third-party-libraries` | 2/3 | 3/3 |
| q21 | `integrations-webgl` | 1/1 | 1/1 |

Cả hai chiến lược có hit trên 5/5 câu. Fixed tạo 499 chunk, trung vị 1.200 ký tự. Heading tạo 811 chunk, trung vị 392 ký tự, lớn nhất 2.581 ký tự do giữ nguyên khối code. Kiểm toàn bộ heading chunk trên 110 trang cho thấy không còn hàng rào Markdown mất cặp. Breadcrumb `PDF Export > Dependencies` đưa tên tính năng vào đoạn vốn mở đầu bằng “None”. Tokenizer giữ toàn bộ `GraphNexus.webGLSupport` và thêm `web`, `gl`, `support`. q09 còn thiếu trang combo dù heading đã xếp trang map mode lên đầu.

## 3. Agentic loop

| Câu | Bước và hành động | Dừng | Flat calls, token vào/ra | Agentic calls, token vào/ra |
|---|---|---|---|---|
| q01 | 1 · `answer` | Đủ bằng chứng | 1 · 632/37 | 2 · 1.030/51 |
| q24 | 4 · `search → follow_links → open_page → search` | Hết bước | 1 · 994/9 | 5 · 9.972/179 |
| q25 | 4 · `search → follow_links → open_page → search` | Hết bước | 1 · 843/9 | 5 · 7.329/244 |

q24 lần theo link từ `graph-nexus` và thêm một mục evidence, rồi mở trang cài đặt. q25 vẫn từ chối vì tài liệu thiếu hướng dẫn Svelte. Agentic thêm 1/4/4 lời gọi và lần lượt thêm 398/8.978/6.486 token vào. Kiểm offline xác nhận nhánh dừng `no_new_evidence`.

## 4. Compiled wiki

> CONFLICT: Nexus PDF chart export requires importing PDFKit and optionally supports SVG-to-PDFKit [graph-nexus-about-security] vs the built-in PDF writer in `chart.export()` requires no extra installation, import, or script tag [graph-nexus-features-pdf-export]

Dòng sinh ở mục `dependencies-security` của `_lint.md` khớp chú thích của trang Security và mục Dependencies của trang PDF Export. Trang `graph-nexus-integrations-third-party-libraries` cũng ghi PDFKit cùng tùy chọn SVG-to-PDFKit. Wiki có 22 bài chủ đề, 20 dòng lint và 300 bullet trong các mục fact, how-to và conflict đều có slug nguồn. Build 110 trang dùng 132 lời gọi, khoảng 241.034/63.437 token vào/ra và $1,1164 theo giá mô phỏng.

## 5. Knowledge graph

Graph đủ 110 trang có **1.069 node**. Các loại node là Symbol 266, Feature 203, Option 125, Value 112, Page 110, Component 96, Method 50, Event 29, Library 29, Mode 27, Section 11 và Object 11.

| Lớp | Cạnh | Theo quan hệ |
|---|---:|---|
| Deterministic | 1.242 | `MENTIONS` 434, `LINKS_TO` 347, `MEMBER_OF` 256, `IN_SECTION` 110, `NEXT` 95 |
| LLM | 810 | `CONFIGURED_BY` 227, `PART_OF` 205, `REQUIRES` 148, `DEFAULT_IS` 103, `ALTERNATIVE_TO` 49, `IGNORES` 33, `INCOMPATIBLE_WITH` 30, `REPLACED_BY` 15 |
| Derived | 1.711 | `MENTIONED_IN` 1.137, `RELATED` 574 |

Trong 811 triple ứng viên, 0 sai ontology, 1 sai evidence (0,12%), 810 được giữ. Lỗi được đếm ở tiêu chí đầu tiên theo thứ tự ontology rồi evidence. Không cần chuẩn hóa type ở đầu mút nào. Build dùng 110 lời gọi, khoảng 147.055/51.421 token vào/ra và $0,8083 theo giá mô phỏng. Lượt stretch riêng thêm 338 cạnh `SIMILAR_TO` (169 cặp hai chiều).

- `view3d —INCOMPATIBLE_WITH→ map mode` (`graph-nexus-features-3d-view`) đúng với câu “`view3d` is ignored while a map is shown.”
- `pageRank —IGNORES→ self links` (`graph-nexus-features-self-links`) đúng với danh sách bốn chỉ số centrality bỏ qua self links.
- `PDF export —REQUIRES→ PDFKit` (`graph-nexus-about-security`) phản ánh đúng chú thích của trang này, một phía của mâu thuẫn q11.
- Cạnh `adaptive organic layout after adding data —REQUIRES→ chart.merge` lọt lọc vì câu trích xuất hiện nguyên văn trong `graph-nexus-best-practices-troubleshooting`. Câu đó gọi `chart.merge()` là “an alternative approach”, và đoạn trước hướng dẫn `chart.expand()` với `fix: 'adaptive'`. Quan hệ `REQUIRES` đã biến cách làm tùy chọn thành điều kiện bắt buộc.

## 6. GraphRAG

q11 có ba seed thực thể `pdf export`, `export`, `nexus` và ba seed trang `integrations-third-party-libraries`, `about-security`, `basics-architecture` (lược tiền tố `graph-nexus-`). Flat xếp top-6 là ba trang seed theo đúng thứ tự đó, rồi `graph-nexus`, `features-chart-export`, `features-pdf-export`.

| Cut-off | Node / cạnh BFS | Trang BFS | Nguồn gold trong context | Trang có passage gold |
|---|---:|---:|---:|---:|
| 40 | 183 / 377 | 48 | 3/3 | 1/3 |
| Tắt | 338 / 820 | 99 | 3/3 | 1/3 |

Ở cả hai cấu hình, context đưa passage `features-pdf-export` nói trình ghi tích hợp vào cùng các fact dẫn `about-security` và `integrations-third-party-libraries` nói dùng PDFKit. Khi tắt cap, sáu passage giữ nguyên và ba fact cuối đổi. Đáp án chuyển từ chọn một phía (0,5) sang nêu mâu thuẫn (1). Một lần chạy với mỗi cấu hình chưa tách được ảnh hưởng của ba fact đổi khỏi biến thiên khi model sinh đáp án.

## 7. Benchmark

Codex CLI chạy từng lời gọi trong thư mục tạm riêng, dùng stdin và tệp kết quả UTF-8. Hai phép thử trực tiếp đã xác nhận fast trả JSON hợp lệ và strong trả đúng chữ tiếng Việt có dấu. Token là ước lượng 4 ký tự/token theo nội dung gửi và nhận. Chi phí so sánh dùng giá giả định $2/$10 cho một triệu token vào/ra trên cả hai tier, vì cả hai dùng cùng model.

**150/150 cặp duy nhất, 0 lỗi, 0 đầu ra judge sai định dạng.** Điểm từng câu nằm trong [benchmark](out/benchmark.md).

| system | accuracy | gold-page recall | latency (s) | LLM calls | tokens in / out | cost / q (USD) | errors |
|---|---|---|---|---|---|---|---|
| closed_book | 30% | 0% | 5.10 | 1.0 | 67 / 43 | 0.0006 | 0 |
| flat | 84% | 93% | 12.07 | 1.0 | 1132 / 51 | 0.0028 | 0 |
| agentic | 90% | 92% | 10.20 | 2.3 | 2586 / 88 | 0.0061 | 0 |
| wiki | 72% | 98% | 4.58 | 1.0 | 1755 / 52 | 0.0040 | 0 |
| graph | 74% | 89% | 4.39 | 1.0 | 2625 / 42 | 0.0057 | 0 |
| hybrid | 86% | 98% | 4.58 | 1.0 | 2734 / 55 | 0.0060 | 0 |

Agentic dẫn single-hop (96%) và aggregation (100%). Flat, agentic, wiki và hybrid đồng hạng multi-hop (87,5%). Flat, agentic và hybrid đồng hạng cross-component (66,7%). Năm hệ RAG đều đạt 100% trên unanswerable. Wiki và hybrid đạt 100% ở conflict q11, còn flat 50%. Dự đoán flat hụt được xác nhận ở conflict. Với q07, agentic bổ sung đúng Betweenness và PageRank trong khi graph thiếu Betweenness. Wiki q02 có recall 100% vì context nhắc tới trang WebGL, nhưng câu trả lời vẫn từ chối. Flat q11 cũng đạt recall 100% và chỉ nêu phía yêu cầu PDFKit.

**Hòa vốn.** Gọi `I` là chi phí build và `D` là chi phí flat trừ chi phí hệ đang xét trên mỗi câu. Khi `D > 0`, số câu hòa vốn là `ceil(I/D)`. Wiki có `I = $1,116438`, `D = −$0,00126256`. Graph có `I = $0,808320`, `D = −$0,00289872`. Cả hai tốn thêm ở mỗi câu và không có điểm hòa vốn hữu hạn trong phép đo này.

**Đối chiếu độc lập.** Codex chấm trước khi xem điểm judge và khớp **5/5**. Điểm kiểm/điểm judge lần lượt là q02/flat 1/1, q07/graph 0,5/0,5, q12/hybrid 0,5/0,5, q18/wiki 0,5/0,5 và q25/agentic 1/1. Ba câu hụt lần lượt thiếu Betweenness, đường xuất SVG cho Unicode và nhịp phát hành major khoảng một năm. Mẫu năm câu có thể bỏ qua thiên lệch của judge dùng chung model với generator.

**Bootstrap.** Hybrid − flat đạt +2 điểm phần trăm, với khoảng phân vị 95% từ **−4,00 đến +8,05** từ 1.000 mẫu ghép cặp theo 25 ID, seed 17. Khoảng chứa 0 nên chưa đủ bằng chứng rằng hybrid tăng accuracy. Đây là một lượt đo, một số nhóm chỉ có 1–3 câu, token và USD là ước lượng.

**Bonus graph thắng.** Trên tám câu multi-hop, cross-component và conflict của lượt chuẩn, graph thấp hơn flat **25 điểm phần trăm** và hybrid hơn **6,25 điểm phần trăm**, dưới ngưỡng 15. Hybrid tăng 0,5 điểm ở q11 nhờ nêu cả hai phía. Graph q17 chỉ lấy trang aggregate links và bỏ thiếu nguồn về quy định beta, còn flat lấy cả hai.

Phép thử riêng giữ facts và đổi thứ tự passage sang BM25 trên cùng tám câu. Graph lấy thêm nguồn beta ở q17 và tăng từ 0 lên 1, trong khi hybrid q11 giảm từ 1 xuống 0,5. Cả hai biến thể cuối cùng ngang điểm flat, nên bảng chuẩn giữ cấu hình ban đầu.

**Bonus global summaries.** `python -m kb.global_rag --ids q07,q21` dùng Louvain seed 17 và có 7 cộng đồng, kích thước 18/25/22/31/8/2/4. Tạo tóm tắt dùng 7 lời gọi, khoảng 89.372/7.271 token vào/ra và thêm $0,251454 chi phí index mô phỏng. Mỗi hệ trả lời bằng một lời gọi cho mỗi câu.

| Câu | Điểm graph → global | Token vào/ra graph → global | USD thêm mỗi câu |
|---|---|---|---:|
| q07 | 0,5 → 0,5 | 2.663/84 → 7.466/67 | 0,009436 |
| q21 | 1 → 0 | 2.181/34 → 5.428/9 | 0,006244 |

Global bổ sung Betweenness ở q07, nhưng judge trừ vì các khẳng định thêm. Ở q21, cộng đồng chứa WebGL vẫn xếp đầu theo BM25. Bản tóm tắt nhắc trang WebGL nhưng làm mất danh sách ngôn ngữ, nên global từ chối còn local graph nêu đúng bảy ngôn ngữ.

## 8. Khuyến nghị

Với một bộ tài liệu SDK thật, tôi sẽ bắt đầu với flat heading BM25 vì đạt 84% accuracy với chi phí mô phỏng $0,0028/câu. Tôi sẽ dùng agentic ở nhóm câu cần nhiều bước kiểm tra nguồn nếu mức tăng từ 84% lên 90% biện minh được cho $0,0061/câu. Với câu có nguồn mâu thuẫn như q11, tôi sẽ kiểm chứng riêng đường wiki hoặc hybrid bằng tập lớn hơn trước khi dùng rộng rãi. Lượt đo này chưa cho thấy wiki hoặc graph có thể bù chi phí index so với flat.
