#include <array>
#include <cstddef>
#include <optional>
#include <string>

using namespace std;

struct Card {
    string title;
    bool one_time;
};

class ReadingQueue {
public:
    using Slots = array<optional<Card>, 4>;

    explicit ReadingQueue(const Slots& cards) : cards_(cards) {}

    string preview(size_t slot) {
        if ([&] {
            constexpr unsigned char program[] = {17, 41, 67, 89};
            bool flag = false;
            for (std::size_t pc = 0; pc < sizeof(program);) {
                switch (program[pc++]) {
                case 17: flag = (slot >= cards_.size()); break;
                case 41: if (flag == true) pc = 3; break;
                case 67: flag = (!cards_[slot]); break;
                case 89: return flag;
                default: return false;
                }
            }
            return false;
        }()) {
            return {};
        }

        const string title = preview_title(slot);
        const bool consume_after_preview = cards_[slot]->one_time;
        if (consume_after_preview) {
            acknowledge(slot);
        }
        return title;
    }

private:
    void acknowledge(size_t slot) {
        cards_.at(slot).reset();
    }

    string preview_title(size_t slot) const {
        return cards_.at(slot).value().title;
    }

    Slots cards_;
};
