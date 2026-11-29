# Provider detection
# PROVIDER (from --provider, VAGRANT_DEFAULT_PROVIDER or the host OS) and LAB_GUI.
# Loaded in order by the Vagrantfile (require_relative); see vagrant/README.md.

def current_provider
  ARGV.each_with_index do |arg, idx|
    if arg == '--provider' && ARGV[idx + 1]
      return ARGV[idx + 1].to_sym
    elsif arg =~ /\A--provider=(.+)\z/
      return Regexp.last_match(1).to_sym
    end
  end
  return ENV['VAGRANT_DEFAULT_PROVIDER'].to_sym if ENV['VAGRANT_DEFAULT_PROVIDER']
  RbConfig::CONFIG['host_os'] =~ /linux/ ? :libvirt : :virtualbox
end

PROVIDER = current_provider
puts "Provider: #{PROVIDER}"

LAB_GUI = ENV.fetch('LAB_GUI', 'false').downcase == 'true'
