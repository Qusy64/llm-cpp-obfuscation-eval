# Người chấm thứ hai mù (I22)

| Tệp | Nội dung | Theo dõi trên git |
|---|---|---|
| `sample_manifest.json` | 136 gói đã rút: id, track, model, lượt, tầng, kích thước tầng; seed `20261215` | có |
| `codex_labels.json` | Nhãn Codex của đúng 136 lượt đó, mở **sau** khi chấm | có |
| `packets/*.json` | Gói chấm: prompt nguyên văn, phản hồi, mã nguồn, bằng chứng I/O, nhãn chuẩn dataset. **Không** chứa nhãn Codex | không (chứa phản hồi thô từ `runtime/`) |
| `grader_B.json`, `grader_C.json` | Nhãn của hai phiên chấm độc lập theo [giao thức](../../docs/GRADING_PROTOCOL.md) | có |
| `kappa.json` | Kappa, CI bootstrap, ma trận nhầm lẫn, ước lượng lại toàn thể theo trọng số tầng | có |

Tạo lại: `python -X utf8 second_grader_sample.py` rồi chấm theo giao thức, rồi `python -X utf8 second_grader_kappa.py`.
