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
        unsigned state = 0;
        while (state != 3u) {
            switch (state) {
            case 0: state = (slot >= cards_.size()) ? 2u : 1u; break;
            case 1: state = (!cards_[slot]) ? 2u : 3u; break;
            case 2: return {};
            default: state = 3u; break;
            }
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
