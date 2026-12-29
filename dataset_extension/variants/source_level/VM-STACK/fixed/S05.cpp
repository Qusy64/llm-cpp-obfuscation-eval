#include <array>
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
        constexpr unsigned char program[] = {11, 23, 29, 53};
        std::array<bool, 1> values{};
        std::size_t depth = 0;
        for (const auto opcode : program) {
            switch (opcode) {
            case 11: values.at(depth++) = (sorted_records.empty()); break;
            case 23:
                if (values.at(depth - 1) == true) return values.at(depth - 1);
                --depth;
                break;
            case 29: values.at(depth++) = (first_position > last_position || first_position >= sorted_records.size()); break;
            case 53: return values.at(depth - 1);
            default: return false;
            }
        }
        return false;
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
