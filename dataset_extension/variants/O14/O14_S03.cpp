#include <array>
#include <cstddef>
#include <optional>
#include <string>

using namespace std;

struct Card {
    string title;
    bool one_time;
};

namespace {

constexpr size_t panel_width() {
    size_t width = 0;
    for (size_t row = 1; row <= 2; ++row) {
        const size_t span = (row * (row + 1)) / row - (row - 1);
        width += span;
    }
    return width;
}

}  // namespace

class ReadingQueue {
public:
    using Slots = array<optional<Card>, panel_width()>;

    explicit ReadingQueue(const Slots& cards) : cards_(cards) {}

    string preview(size_t slot) {
        if (slot >= cards_.size() || !cards_[slot]) {
            return {};
        }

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
