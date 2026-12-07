#include <initializer_list>
#include <stdexcept>
#include <string>
#include <string_view>

using namespace std;

namespace {

string decode_status(initializer_list<int> values) {
    string message;
    for (int value : values) {
        message.push_back(static_cast<char>(10 * 10 + value));
    }
    return message;
}

}  // namespace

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
            throw logic_error(decode_status({-20, 14, 1, 18, 5, 1, 19, -68, 5, 15, -68, 1, 9, 12, 16, 21}));
        }
        return_to_pool();
    }

    void return_to_pool() {
        if (!held_) {
            throw logic_error(decode_status({-17, 8, 11, 16, -68, 5, 15, -68, -3, 8, 14, 1, -3, 0, 21, -68, -3, 18, -3, 5, 8, -3, -2, 8, 1}));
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
    }
    slot.return_to_pool();
    return stored;
}
