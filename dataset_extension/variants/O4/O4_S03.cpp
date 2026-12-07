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
        if (slot >= cards_.size() || !cards_[slot]) {
            return {};
        }

        [[maybe_unused]] const size_t group_count = 2;
        [[maybe_unused]] const bool multiline = false;
        const bool consume_after_preview = cards_[slot]->one_time;
        if (consume_after_preview) {
            acknowledge(slot);
        }
        return preview_title(slot);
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
