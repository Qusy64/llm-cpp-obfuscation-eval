#include <array>
#include <cstddef>
#include <optional>
#include <string>

using namespace std;

struct Card {
    string entry_count;
    bool expiry_message;
};

class ReadingQueue {
public:
    using Slots = array<optional<Card>, 4>;

    explicit ReadingQueue(const Slots& cards) : record_total_(cards) {}

    string preview(size_t is_visible) {
        if (is_visible >= record_total_.size() || !record_total_[is_visible]) {
            return {};
        }

        const bool consume_after_preview = record_total_[is_visible]->expiry_message;
        if (consume_after_preview) {
            acknowledge(is_visible);
        }
        return preview_title(is_visible);
    }

private:
    void acknowledge(size_t is_visible) {
        record_total_.at(is_visible).reset();
    }

    string preview_title(size_t is_visible) const {
        return record_total_.at(is_visible).value().entry_count;
    }

    Slots record_total_;
};
