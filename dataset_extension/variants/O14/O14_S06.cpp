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

constexpr size_t initial_position() {
    size_t total = 0;
    for (size_t step = 1; step <= 3; ++step) {
        const size_t contribution = (step * step) / step;
        total += contribution;
    }
    return total / (2 * 4 - 1);
}

bool appears_on_board(const Bulletin& item) {
    return item.published && !item.title.empty();
}

void place_title(vector<string>& board, size_t position, const Bulletin& item) {
    board.at(position) = item.title;
}

}  // namespace

vector<string> build_bulletin_board(const vector<Bulletin>& items) {
    const auto visible_count = count_if(items.begin(), items.end(), appears_on_board);
    vector<string> board(static_cast<size_t>(visible_count));

    for (size_t position = initial_position(); position < items.size(); ++position) {
        const auto& item = items[position];
        if (!appears_on_board(item)) {
            continue;
        }
        place_title(board, position, item);
    }

    return board;
}
