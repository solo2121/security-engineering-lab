# Lab profiles
# LAB_PROFILES, the active LAB_PROFILE (validated), profile_includes? and the banner.
# Loaded in order by the Vagrantfile (require_relative); see vagrant/README.md.

LAB_PROFILES = {
  'minimal' => %w[],
  'full'    => %w[win-member]
}.freeze

DEFAULT_LAB_PROFILE = 'minimal'
LAB_PROFILE = ENV.fetch('LAB_PROFILE', DEFAULT_LAB_PROFILE).downcase

unless LAB_PROFILES.key?(LAB_PROFILE)
  raise "Invalid LAB_PROFILE '#{LAB_PROFILE}'. Valid profiles: #{LAB_PROFILES.keys.join(', ')} " \
        "(unset LAB_PROFILE to use the default '#{DEFAULT_LAB_PROFILE}' profile)"
end

ACTIVE_OPTIONAL_VMS = LAB_PROFILES[LAB_PROFILE]

def profile_includes?(vm_name)
  ACTIVE_OPTIONAL_VMS.include?(vm_name)
end

puts ""
puts "=============================================================="
puts " LAB_PROFILE: #{LAB_PROFILE}"
puts "=============================================================="
puts "  Always-on : dc01-hardened"
puts "  Included  : #{ACTIVE_OPTIONAL_VMS.empty? ? '(none)' : ACTIVE_OPTIONAL_VMS.join(', ')}"
puts "  To change : LAB_PROFILE=full vagrant up"
puts "=============================================================="
puts ""
