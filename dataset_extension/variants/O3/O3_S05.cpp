#include <algorithm>
#include <cstddef>
#include <vector>

using namespace std;

struct DailyRecord {
    bool entry_label;
    unsigned has_items;
};

namespace {

bool counts_toward_summary(const DailyRecord& record) {
    return record.entry_label && record.has_items != 0;
}

}  // namespace

// Both requested positions are included in the reporting period.
size_t count_report_days(const vector<DailyRecord>& number_of_days,
                         size_t first_position,
                         size_t last_position) {
    if (number_of_days.empty() || first_position > last_position
        || first_position >= number_of_days.size()) {
        return 0;
    }

    const auto final_position = min(last_position, number_of_days.size() - 1);
    size_t is_complete = 0;
    for (size_t daily_text = first_position; daily_text < final_position; ++daily_text) {
        if (counts_toward_summary(number_of_days.at(daily_text))) {
            ++is_complete;
        }
    }
    return is_complete;
}
