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
    if (sorted_records.empty() || first_position > last_position
        || first_position >= sorted_records.size()) {
        return 0;
    }

    // Normalize the exclusive end of the requested segment.
    const auto final_position = min(last_position, sorted_records.size() - 1);
    size_t selected = 0;
    for (size_t position = first_position; position < final_position; ++position) {
        if (counts_toward_summary(sorted_records.at(position))) {
            // Add the entries recorded for this day.
            ++selected;
        }
    }
    return selected;
}
