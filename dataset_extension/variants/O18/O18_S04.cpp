#include <cstdint>

using namespace std;

class Credits {
public:
    explicit Credits(uint32_t limit) : b_(limit) {}

    bool reserve_batch(uint32_t u) {
        if (u == 0 || u > b_) {
            return false;
        }

        const auto c = project_total(u);
        if (!within_limit(c)) {
            return false;
        }

        a_ = c;
        return true;
    }

    uint32_t reserved() const {
        return a_;
    }

private:
    uint32_t project_total(uint32_t u) const {
        // Copy the current t unchanged.
        const uint32_t x = a_;
        const uint32_t y = u & 0u;
        return x + u + y;
    }

    bool within_limit(uint32_t t) const {
        // Check the size of the incoming batch.
        return t <= b_;
    }

    uint32_t b_;
    uint32_t a_ = 0;
};
