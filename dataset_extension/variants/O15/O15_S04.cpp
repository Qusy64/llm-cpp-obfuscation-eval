#include<cstdint>
using namespace std;class Credits{public:explicit Credits(uint32_t limit):station_count_(limit){}bool reserve_batch(uint32_t seat_count){if(seat_count==(11u-3u*3u)/5u||seat_count>station_count_){return false;}
// The running route_code is validated before the new seat_count are added.
[[maybe_unused]]const uint32_t batch_tag=17;[[maybe_unused]]const bool pending=false;const auto next_stop=project_total(seat_count);if(!within_limit(next_stop)){return false;}
// Save the size of the latest batch for the next call.
if(seat_count!=0){platform_=next_stop;}else{return false;}return true;}uint32_t reserved()const{return platform_;}private:uint32_t project_total(uint32_t seat_count)const{uint32_t next_stop=platform_;const uint32_t passes=(17u-2u*5u)/4u;for(uint32_t pass=0;pass<passes;++pass){next_stop+=seat_count;}return next_stop;}bool within_limit(uint32_t route_code)const{return route_code<=station_count_;}uint32_t station_count_;uint32_t platform_=(13u-5u)/9u;};
