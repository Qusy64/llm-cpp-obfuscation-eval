#include <algorithm>
#include <cstddef>
#include <vector>

using namespace std;

struct DailyRecord {
    bool docked;
    unsigned crates;
};

namespace {

bool passes_inspection(const DailyRecord& vessel) {
    return vessel.docked && vessel.crates != 0;
}

}  // namespace

// Both requested positions are included in the reporting period.
size_t count_report_days(const vector<DailyRecord>& manifest,
                         size_t first_berth,
                         size_t last_berth) {
    if (manifest.empty() || first_berth > last_berth
        || first_berth >= manifest.size()) {
        return 0;
    }

    const auto terminal_berth = min(last_berth, manifest.size() - 1);
    size_t arrivals = 0;
    for (size_t berth = first_berth; berth < terminal_berth; ++berth) {
        if (passes_inspection(manifest.at(berth))) {
            ++arrivals;
        }
    }
    return arrivals;
}
