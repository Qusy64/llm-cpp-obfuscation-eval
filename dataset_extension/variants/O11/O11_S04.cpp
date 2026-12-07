#include <cstdint>

using namespace std;

class Credits {
public:
    explicit Credits(uint32_t limit) : limit_(limit) {}

    bool reserve_batch(uint32_t units) {
        if (units == 0 || units > limit_) {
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
        for (unsigned pass = 0; pass < 1; ++pass) {
            projected += units;
        }
        return projected;
    }

    bool within_limit(uint32_t total) const {
        return total <= limit_;
    }

    uint32_t limit_;
    uint32_t reserved_ = 0;
};
