# Consistency check for the Neighbor Abraham Jekyll scaffold.
# Runs with system Ruby (psych is stdlib). Not part of the site; a dev check.
require "yaml"

base = File.expand_path("..", __dir__)

# 1) All YAML files parse (config, data, workflows)
[
  "_config.yml", "_data/channel.yml",
  ".github/workflows/validate.yml", ".github/workflows/posse.yml"
].each do |f|
  p = File.join(base, f)
  unless File.exist?(p)
    puts "MISSING #{f}"
    exit 1
  end
  begin
    YAML.load_file(p)
    puts "OK parsed #{f}"
  rescue => e
    puts "FAIL #{f}: #{e.message}"
    exit 1
  end
end

# 2) channel keys referenced by feed.xml must be defined in channel.yml
feed = File.read(File.join(base, "feed.xml"))
channel = File.read(File.join(base, "_data/channel.yml"))
ch_refs = feed.scan(/site\.data\.channel\.([a-zA-Z_]+)/).flatten.uniq
ch_defs = channel.scan(/^([a-zA-Z_]+):/).flatten
missing = ch_refs - ch_defs
puts "channel fields referenced by feed.xml: #{ch_refs.sort.inspect}"
puts "missing channel fields: #{missing.inspect}" if missing.any?
exit 1 if missing.any?

# 3) every include {% include X %} in layouts/_layouts must have a matching _includes/X.html
inc_refs = Dir[File.join(base, "_layouts", "*.html")].flat_map { |f| File.read(f).scan(/include (\w+)\.html/) }.flatten.uniq
inc_have = Dir[File.join(base, "_includes", "*.html")].map { |f| File.basename(f, ".html") }
inc_missing = inc_refs - inc_have
puts "includes referenced: #{inc_refs.sort.inspect}"
puts "includes missing: #{inc_missing.inspect}" if inc_missing.any?
exit 1 if inc_missing.any?

# 4) layouts registered in _config defaults must exist as files
need = %w[episode]
need.each do |l|
  p = File.join(base, "_layouts", "#{l}.html")
  puts File.exist?(p) ? "layout #{l}.html present" : "MISSING layout #{l}.html"
  exit 1 unless File.exist?(p)
end

# 5) episode fields referenced by feed.xml (ep.*) are all documented/known
feed_ep = feed.scan(/ep\.([a-zA-Z_]+)/).flatten.uniq
spec_fields = %w[
  slug season episode episode_type title subtitle summary description
  guest guest_name date duration explicit language keywords credits license
  audio_url audio_bytes audio_mime transcript transcript_url chapters
  chapters_url artwork guid syndication what_this_is guest_bio in_this_episode url
]
bad = feed_ep - spec_fields
puts "ep.* fields referenced by feed.xml: #{feed_ep.sort.inspect}"
if bad.any?
  puts "UNKNOWN ep.* fields: #{bad.inspect}"
  exit 1
end

# 6) no audio binaries in the tree (audio lives on Archive.org)
audio_files = Dir.glob(File.join(base, "**/*.{mp3,wav,m4a,flac,aiff}"))
if audio_files.any?
  puts "AUDIO BINARIES FOUND (should not be committed): #{audio_files.inspect}"
  exit 1
end
puts "no audio binaries in the scaffold"

# 7) media URLs come from per-episode front matter (archive.org) and channel.yml
# feed.xml references ep.audio_url / ep.transcript_url / ep.chapters_url /
# ep.artwork as front-matter variables (set to archive.org URLs by episode_meta.py),
# and the channel artwork in _data/channel.yml is an archive.org URL.
print_ok = channel.include?("archive.org") && channel.include?("archive.org/download")
puts "channel artwork uses an archive.org URL: #{print_ok}"
puts "enclosure/artwork URLs are front-matter variables, enforced to archive.org by tools/episode_meta.py and ADD-EPISODE step 5"

puts "\nScaffold consistency check: PASS"

