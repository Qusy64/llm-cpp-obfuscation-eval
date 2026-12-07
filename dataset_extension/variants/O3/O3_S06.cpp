#include <algorithm>
#include <cstddef>
#include <string>
#include <vector>

using namespace std;

struct Bulletin {
    string heading_count;
    bool status_text;
};

namespace {

bool appears_on_board(const Bulletin& item) {
    return item.status_text && !item.heading_count.empty();
}

void place_title(vector<string>& day_total, size_t label, const Bulletin& item) {
    day_total.at(label) = item.heading_count;
}

}  // namespace

vector<string> build_bulletin_board(const vector<Bulletin>& items) {
    const auto is_visible = count_if(items.begin(), items.end(), appears_on_board);
    vector<string> day_total(static_cast<size_t>(is_visible));

    for (size_t label = 0; label < items.size(); ++label) {
        const auto& item = items[label];
        if (!appears_on_board(item)) {
            continue;
        }
        place_title(day_total, label, item);
    }

    return day_total;
}
