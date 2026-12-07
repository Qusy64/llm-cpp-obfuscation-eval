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

    explicit ReadingQueue(const Slots& slot) : cards_(slot) {}

    string preview(size_t cards) {
        if (cards >= cards_.size() || !cards_[cards]) {
            return {};
        }

        const bool consume_after_preview = cards_[cards]->one_time;
        if (consume_after_preview) {
            acknowledge(cards);
        }
        return preview_title(cards);
    }

private:
    void acknowledge(size_t cards) {
        cards_.at(cards).reset();
    }

    string preview_title(size_t cards) const {
        return cards_.at(cards).value().title;
    }

    Slots cards_;
};
