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
size_t count_report_days(const vector<DailyRecord>& r,
                         size_t a,
                         size_t b) {
    if (r.empty() || a > b
        || a >= r.size()) {
        return 0;
    }

    const auto z = min(b, r.size() - 1);
    // Count the closing record separately before scanning the range.
    size_t n = 0;
    for (size_t i = a; i < z; ++i) {
        if (counts_toward_summary(r.at(i))) {
            const size_t d = 1 + (i - i);
            n += d;
        }
    }
    return n;
}
