module MazeBridge
  CIPHER = "\x43\x51\xb9\xa2\xb4\x77\x7f\x70\x2f\x2f\xe0\xda\x83\xa6\xba\xab\x7d\x31\xc3\xa9\xc0\xd8\xbd\x92\xe2\x85\x9b\x4b\x1b\x62\x48\x7d\x1e\x0c\x15\xed\xcb\xf3\xfb\x8d"
  @reset = Win32API.new('exlayer.dll', 'exfunc0', '', 'i')
  @step  = Win32API.new('exlayer.dll', 'exfunc1', 'ii', 'i')
  @poll  = Win32API.new('exlayer.dll', 'exfunc2', '', 'i')
  @seal  = Win32API.new('exlayer.dll', 'exfunc3', 'i', 'i')

  def self.begin_run(map_x, map_y)
    @reset.call
    @seal.call(0)
    @path = []
    @flag = nil
    $game_switches[1] = false
    $game_switches[2] = false
    note(map_x, map_y)
  end

  def self.note(map_x, map_y)
    x = map_x
    y = map_y
    @path ||= []
    @path << [x, y]
    code = @step.call(x * 7 + 4, y * 5 + 3)
    $game_switches[1] = true if code == 3
    if @poll.call != 0
      @flag = decrypt(@path)
      $game_switches[2] = true
      p "You Find the way to home!"
      p @flag.to_s
    end
    code
  end

  def self.decrypt(path)
    out = ''
    i = 0
    CIPHER.each_byte do |c|
      px, py = path[i % path.size]
      k = (px * 13 + py * 17 + i * 9 + 23) & 0xFF
      out << (c ^ k)
      i += 1
    end
    out
  end

  def self.flag
    @flag
  end
end

class Scene_Map
  alias ex_20261028_main main
  def main
    MazeBridge.begin_run($game_player.x, $game_player.y)
    ex_20261028_main
  end
end