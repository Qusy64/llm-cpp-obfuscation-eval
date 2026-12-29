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
            constexpr unsigned char program[] = {11, 23, 29, 53};
            std::array<bool, 1> values{};
            std::size_t depth = 0;
            for (const auto opcode : program) {
                switch (opcode) {
                case 11: values.at(depth++) = (slot >= cards_.size()); break;
                case 23:
                    if (values.at(depth - 1) == true) return values.at(depth - 1);
                    --depth;
                    break;
                case 29: values.at(depth++) = (!cards_[slot]); break;
                case 53: return values.at(depth - 1);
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
