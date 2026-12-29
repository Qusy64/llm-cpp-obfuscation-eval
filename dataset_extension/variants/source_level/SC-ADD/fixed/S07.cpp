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
                constexpr std::array<unsigned char, 25> code{0x84, 0x9d, 0xa0, 0xa5, 0x51, 0x9a, 0xa4, 0x51, 0x92, 0x9d, 0xa3, 0x96, 0x92, 0x95, 0xaa, 0x51, 0x92, 0xa7, 0x92, 0x9a, 0x9d, 0x92, 0x93, 0x9d, 0x96};
                std::array<char, 26> decoded{};
                for (std::size_t index = 0; index < code.size(); ++index) {
                    decoded[index] = static_cast<char>(code[index] - 49u);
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
