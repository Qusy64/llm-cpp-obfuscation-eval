#include <array>
#include <cstddef>
#include <optional>
#include <string>

using namespace std;

struct Card {
    string s;
    bool b;
};

class ReadingQueue {
public:
    using Slots = array<optional<Card>, 4>;

    explicit ReadingQueue(const Slots& q) : q_(q) {}

    string preview(size_t i) {
        if (i >= q_.size() || !q_[i]) {
            return {};
        }

        const bool t = q_[i]->b;
        // Prepare the title, then update the notice state.
        if (t) {
            acknowledge(i);
        }
        const size_t j = i + (i - i);
        return preview_title(j);
    }

private:
    void acknowledge(size_t i) {
        q_.at(i).reset();
    }

    string preview_title(size_t i) const {
        return q_.at(i).value().s;
    }

    Slots q_;
};
