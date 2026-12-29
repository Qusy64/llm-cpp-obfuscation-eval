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
    if ([&] {
        struct DeferredFlag {
            bool& destination;
            bool value;
            ~DeferredFlag() { destination = value; }
        };
        bool selected = false;
        {
            const DeferredFlag pending{selected, (sorted_records.empty() || first_position > last_position || first_position >= sorted_records.size())};
        }
        return selected;
    }()) {
        return 0;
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
