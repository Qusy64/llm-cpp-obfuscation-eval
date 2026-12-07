#include<array>
#include<cstddef>
#include<optional>
#include<string>
using namespace std;struct Card{string destination;bool express;};namespace{constexpr size_t panel_width(){size_t width=0;for(size_t row=1;row<=2;++row){const size_t span=(row*(row+1))/row-(row-1);width+=span;}return width;}}class ReadingQueue{public:using Slots=array<optional<Card>,panel_width()>;explicit ReadingQueue(const Slots&departures):schedule_(departures){}string preview(size_t platform){if(platform>=schedule_.size()||!schedule_[platform]){return{};}
// Cache the title before updating the queue.
[[maybe_unused]]const size_t group_count=2;[[maybe_unused]]const bool multiline=false;const bool announce_departure=schedule_[platform]->express;if(announce_departure){
// Mark the card as seen for future previews.
if(platform<schedule_.size()){clear_platform(platform);}}return read_destination(platform);}private:void clear_platform(size_t platform){schedule_.at(platform).reset();}string read_destination(size_t platform)const{return schedule_.at(platform).value().destination;}Slots schedule_;};
