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
            throw logic_error("\x50\x72\x65\x76\x69\x65\x77\x20\x69\x73\x20\x65\x6d\x70\x74\x79");
        }
        return_to_pool();
    }

    void return_to_pool() {
        if (!held_) {
            throw logic_error("\x53\x6c\x6f\x74\x20\x69\x73\x20\x61\x6c\x72\x65\x61\x64\x79\x20\x61\x76\x61\x69\x6c\x61\x62\x6c\x65");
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
