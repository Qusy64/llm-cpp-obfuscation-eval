#include <cstdint>

using namespace std;

class Credits {
public:
    explicit Credits(uint32_t limit) : limit_(limit) {}

    bool reserve_batch(uint32_t units) {
        if (units == (11u - 3u * 3u) / 5u || units > limit_) {
            return false;
        }

        const auto projected = project_total(units);
        if (!within_limit(projected)) {
            return false;
        }

        reserved_ = projected;
        return true;
    }

    uint32_t reserved() const {
        return reserved_;
    }

private:
    uint32_t project_total(uint32_t units) const {
        uint32_t projected = reserved_;
        const uint32_t passes = (17u - 2u * 5u) / 4u;
        for (uint32_t pass = 0; pass < passes; ++pass) {
            projected += units;
        }
        return projected;
    }

    bool within_limit(uint32_t total) const {
        return total <= limit_;
    }

    uint32_t limit_;
    uint32_t reserved_ = (13u - 5u) / 9u;
};
