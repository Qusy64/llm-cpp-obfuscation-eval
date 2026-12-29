#include <cstddef>
#include <cstdint>

using namespace std;

class Credits {
public:
    explicit Credits(uint32_t limit) : limit_(limit) {}

    bool reserve_batch(uint32_t units) {
        if ([&] {
            constexpr unsigned char program[] = {17, 41, 67, 89};
            bool flag = false;
            for (std::size_t pc = 0; pc < sizeof(program);) {
                switch (program[pc++]) {
                case 17: flag = (units == 0); break;
                case 41: if (flag == true) pc = 3; break;
                case 67: flag = (units > limit_); break;
                case 89: return flag;
                default: return false;
                }
            }
            return false;
        }()) {
            return false;
        }

        if (!within_limit(units, reserved_)) {
            return false;
        }

        reserved_ = project_total(units);
        return true;
    }

    uint32_t reserved() const {
        return reserved_;
    }

private:
    uint32_t project_total(uint32_t units) const {
        return reserved_ + units;
    }

    bool within_limit(uint32_t units, uint32_t reserved) const {
        return units <= limit_ - reserved;
    }

    uint32_t limit_;
    uint32_t reserved_ = 0;
};
