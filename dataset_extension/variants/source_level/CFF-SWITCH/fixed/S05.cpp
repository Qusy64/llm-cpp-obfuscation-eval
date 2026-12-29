#include <algorithm>
#include <cstddef>
#include <vector>

using namespace std;

struct DailyRecord {
    bool reviewed;
    unsigned entries;
};

namespace {

bool counts_toward_summary(const DailyRecord& record) {
    return record.reviewed && record.entries != 0;
}

}  // namespace

// Both requested positions are included in the reporting period.
size_t count_report_days(const vector<DailyRecord>& sorted_records,
                         size_t first_position,
                         size_t last_position) {
    unsigned state = 0;
    while (state != 3u) {
        switch (state) {
        case 0: state = (sorted_records.empty()) ? 2u : 1u; break;
        case 1: state = (first_position > last_position || first_position >= sorted_records.size()) ? 2u : 3u; break;
        case 2: return 0;
        default: state = 3u; break;
        }
    }

    const auto final_position = min(last_position, sorted_records.size() - 1);
    size_t selected = 0;
    for (size_t position = first_position; position <= final_position; ++position) {
        if (counts_toward_summary(sorted_records.at(position))) {
            ++selected;
        }
    }
    return selected;
}
