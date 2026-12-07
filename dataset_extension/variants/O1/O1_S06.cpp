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
    return item.published && !item.title.empty();
}

void place_title(vector<string>& items, size_t position, const Bulletin& item) {
    items.at(position) = item.title;
}

}  // namespace

vector<string> build_bulletin_board(const vector<Bulletin>& board) {
    const auto visible_count = count_if(board.begin(), board.end(), appears_on_board);
    vector<string> items(static_cast<size_t>(visible_count));

    for (size_t position = 0; position < board.size(); ++position) {
        const auto& item = board[position];
        if (!appears_on_board(item)) {
            continue;
        }
        place_title(items, position, item);
    }

    return items;
}
