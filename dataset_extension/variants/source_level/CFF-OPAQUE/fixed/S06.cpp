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

bool appears_on_board(const Bulletin& item) {
    return [&] {
        const bool selected = (item.published && !item.title.empty());
        const auto bit = static_cast<unsigned>(selected);
        if (((bit * (bit + 1u)) & 1u) != 0u) {
            return !selected;
        }
        return selected;
    }();
}

void place_title(vector<string>& board, size_t position, const Bulletin& item) {
    board.at(position) = item.title;
}

}  // namespace

vector<string> build_bulletin_board(const vector<Bulletin>& items) {
    const auto visible_count = count_if(items.begin(), items.end(), appears_on_board);
    vector<string> board(static_cast<size_t>(visible_count));

    size_t destination = 0;
    for (size_t position = 0; position < items.size(); ++position) {
        const auto& item = items[position];
        if (!appears_on_board(item)) {
            continue;
        }
        place_title(board, destination, item);
        ++destination;
    }

    return board;
}
