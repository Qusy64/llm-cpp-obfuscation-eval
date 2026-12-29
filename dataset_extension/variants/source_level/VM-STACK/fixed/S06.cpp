#include <array>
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
        constexpr unsigned char program[] = {11, 23, 29, 53};
        std::array<bool, 1> values{};
        std::size_t depth = 0;
        for (const auto opcode : program) {
            switch (opcode) {
            case 11: values.at(depth++) = (item.published); break;
            case 23:
                if (values.at(depth - 1) == false) return values.at(depth - 1);
                --depth;
                break;
            case 29: values.at(depth++) = (!item.title.empty()); break;
            case 53: return values.at(depth - 1);
            default: return false;
            }
        }
        return false;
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
