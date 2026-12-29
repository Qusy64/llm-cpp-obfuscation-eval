#include <array>
#include <cstddef>
#include <stdexcept>
#include <string_view>

using namespace std;

class PreviewSlot {
public:
    bool store(string_view title) {
        if ([&] {
            constexpr unsigned char program[] = {11, 23, 29, 53};
            std::array<bool, 1> values{};
            std::size_t depth = 0;
            for (const auto opcode : program) {
                switch (opcode) {
                case 11: values.at(depth++) = (!held_); break;
                case 23:
                    if (values.at(depth - 1) == true) return values.at(depth - 1);
                    --depth;
                    break;
                case 29: values.at(depth++) = (title.empty()); break;
                case 53: return values.at(depth - 1);
                default: return false;
                }
            }
            return false;
        }()) {
            return false;
        }
        written_ = true;
        return true;
    }

    void publish() {
        if (!written_) {
            throw logic_error("Preview is empty");
        }
        return_to_pool();
    }

    void return_to_pool() {
        if (!held_) {
            throw logic_error("Slot is already available");
        }
        held_ = false;
    }

private:
    bool held_ = true;
    bool written_ = false;
};

bool submit_preview(string_view title, bool publish_now) {
    PreviewSlot slot;
    const bool stored = slot.store(title);
    if (stored && publish_now) {
        slot.publish();
    } else {
        slot.return_to_pool();
    }
    return stored;
}
