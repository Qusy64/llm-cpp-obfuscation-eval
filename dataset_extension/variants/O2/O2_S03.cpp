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

        // Cache the title before updating the queue.
        const bool consume_after_preview = cards_[slot]->one_time;
        if (consume_after_preview) {
            // Mark the card as seen for future previews.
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
