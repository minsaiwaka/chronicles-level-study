from paths import GEN
# Service ladders terminate at the ends of the two glass spans.
ladders = (816, 3248)
entry, first_step, atrium = -1312, -1168, -1052
rail, rail_width = 2048, 64
west, east = ladders
decks = [
    (entry - 208, first_step, -208), (first_step, atrium, -272),
    (atrium, west, -384), (west + 544, east - 112, -384),
    (east, east + 320, -384), (west, west + 496, 0),
    (west + 512, rail, 0), (rail, rail + rail_width, 64),
    (rail + rail_width, east, 0), (east, 3740, 0), (4470, 5510, 0),
]
# rear route left and right endpoints, height, two bridge centers, and camera depth
lanes=[(266,796,-384,304,754,876),(1700,2460,0,1760,2400,876),(3400,4650,0,3510,4550,942)]
# Chapter, first riser, tread length, count, upper elevation, stair center Y.
stairs=[(0,-912,23,16,-384,578),(0,378,23,16,-384,578),
        (1,860,23,48,0,487),(2,2308,23,48,0,487)]
lower_limits=[(-1010,680),(810,2030),(2220,3610)]
# Each cabinet has its own collection object. The two quest pieces live in chests.
cases=[(-475,-384,5),(2750,0,6),(-630,-548,7),(80,-548,8),(1170,-548,9),
       (2485,-548,10),(1460,0,11),(4720,0,12),(3360,-548,13)]
assert len({c[2] for c in cases})==len(cases)
shadows=[(393,705,-384),(1900,2170,0),(3910,4140,0)]
def emit():
    def entries(vals):return ','.join('{'+','.join(str(float(v))+'f' for v in row)+'}' for row in vals)
    rows=[('Deck','decks',decks),('Lane','lanes',lanes),('Case','cases',cases),('Stair','stairs',stairs),('Bounds','lowerBounds',lower_limits),('Shade','shades',shadows)]
    ladder_table = 'static constexpr float serviceLadders[] = {' + ','.join(str(x) + '.f' for x in ladders) + '};\n'
    (GEN/'MuseumLayout.inc').write_text(ladder_table+'\n'.join('static constexpr '+t+' '+n+'[]={'+entries(v)+'};' for t,n,v in rows)+'\n')
if __name__=='__main__':emit()
