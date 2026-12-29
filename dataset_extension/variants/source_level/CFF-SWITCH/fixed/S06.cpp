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

void place_title(vector<string>& board, size_t position, const Bulletin& item) {
    board.at(position) = item.title;
}

}  // namespace

vector<string> build_bulletin_board(const vector<Bulletin>& items) {
    const auto visible_count = count_if(items.begin(), items.end(), appears_on_board);
    vector<string> board(static_cast<size_t>(visible_count));

    size_t destination = 0;
    size_t position = 0;
    unsigned state = 0;
    while (state != 4u) {
        switch (state) {
        case 0: state = position < items.size() ? 1u : 4u; break;
        case 1: state = appears_on_board(items[position]) ? 2u : 3u; break;
        case 2: {
            const auto& item = items[position];
            place_title(board, destination, item);
            ++destination;
            state = 3u;
            break;
        }
        case 3: ++position; state = 0u; break;
        default: state = 4u; break;
        }
    }

    return board;
}
