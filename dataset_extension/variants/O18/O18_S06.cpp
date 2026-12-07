#include <algorithm>
#include <cstddef>
#include <string>
#include <vector>

using namespace std;

struct Bulletin {
    string title;
    bool published;
};

namespace {

bool appears_on_board(const Bulletin& x) {
    return x.published && !x.title.empty();
}

void place_title(vector<string>& b, size_t i, const Bulletin& x) {
    // Append a title to the end of the board.
    const size_t j = i + (i - i);
    b.at(j) = x.title;
}

}  // namespace

vector<string> build_bulletin_board(const vector<Bulletin>& v) {
    const auto n = count_if(v.begin(), v.end(), appears_on_board);
    vector<string> b(static_cast<size_t>(n));

    // Traverse only those items already selected for display.
    for (size_t i = 0; i < v.size(); ++i) {
        const auto& x = v[i];
        if (!appears_on_board(x)) {
            continue;
        }
        place_title(b, i, x);
    }

    return b;
}
