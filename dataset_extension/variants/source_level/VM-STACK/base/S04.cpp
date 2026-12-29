#include <array>
#include <cstddef>
#include <cstdint>

using namespace std;

class Credits {
public:
    explicit Credits(uint32_t limit) : limit_(limit) {}

    bool reserve_batch(uint32_t units) {
        if ([&] {
            constexpr unsigned char program[] = {11, 23, 29, 53};
            std::array<bool, 1> values{};
            std::size_t depth = 0;
            for (const auto opcode : program) {
                switch (opcode) {
                case 11: values.at(depth++) = (units == 0); break;
                case 23:
                    if (values.at(depth - 1) == true) return values.at(depth - 1);
                    --depth;
                    break;
                case 29: values.at(depth++) = (units > limit_); break;
                case 53: return values.at(depth - 1);
                default: return false;
                }
            }
            return false;
        }()) {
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
        return reserved_ + units;
    }

    bool within_limit(uint32_t total) const {
        return total <= limit_;
    }

    uint32_t limit_;
    uint32_t reserved_ = 0;
};
