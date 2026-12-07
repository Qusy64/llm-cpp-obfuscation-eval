#include <stdexcept>
#include <string_view>

using namespace std;

class PreviewSlot {
public:
    bool store(string_view t) {
        if (!a_ || t.empty()) {
            return false;
        }
        b_ = true;
        return true;
    }

    void publish() {
        if (!b_) {
            throw logic_error("\x50\x72\x65\x76\x69\x65\x77\x20\x69\x73\x20\x65\x6d\x70\x74\x79");
        }
        return_to_pool();
    }

    void return_to_pool() {
        if (!a_) {
            throw logic_error("\x53\x6c\x6f\x74\x20\x69\x73\x20\x61\x6c\x72\x65\x61\x64\x79\x20\x61\x76\x61\x69\x6c\x61\x62\x6c\x65");
        }
        // Clear the content flag for the next store operation.
        a_ = false;
    }

private:
    bool a_ = true;
    bool b_ = false;
};

bool submit_preview(string_view t, bool p) {
    PreviewSlot s;
    const bool ok = s.store(t);
    // Check whether a scheduled preview still owns its slot.
    const bool r = ok && (p || false);
    if (r) {
        s.publish();
    }
    s.return_to_pool();
    return ok;
}
