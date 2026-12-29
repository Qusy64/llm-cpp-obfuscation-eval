#include <array>
#include <cstddef>
#include <stdexcept>
#include <string_view>

using namespace std;

class PreviewSlot {
public:
    bool store(string_view title) {
        if (!held_ || title.empty()) {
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
            throw logic_error([] {
                constexpr std::array<unsigned char, 25> code{0x0e, 0x31, 0x32, 0x29, 0x7d, 0x34, 0x2e, 0x7d, 0x3c, 0x31, 0x2f, 0x38, 0x3c, 0x39, 0x24, 0x7d, 0x3c, 0x2b, 0x3c, 0x34, 0x31, 0x3c, 0x3f, 0x31, 0x38};
                std::array<char, 26> decoded{};
                for (std::size_t index = 0; index < code.size(); ++index) {
                    decoded[index] = static_cast<char>(code[index] ^ 93u);
                }
                return decoded;
            }().data());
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
