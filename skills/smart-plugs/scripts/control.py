"""Local, identity-bound control for Wemo smart plugs named in a config file."""
import argparse
import ipaddress
import json
import os
import socket
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

CONFIG = Path(os.environ.get('SMART_PLUGS_CONFIG', Path(__file__).resolve().parents[1] / 'devices.json'))
TYPE = 'urn:Belkin:service:basicevent:1'


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())


def load_config():
    if not CONFIG.is_file():
        raise SystemExit(f'no config at {CONFIG}; run `discover` and write one (see SKILL.md)')
    data = json.loads(CONFIG.read_text())
    ipaddress.ip_network(data['network'])
    for name, plug in data['plugs'].items():
        if not plug.get('serial'):
            raise SystemExit(f'plug {name} has no serial')
    return data


def read_xml(request):
    with HTTP.open(request, timeout=4) as response:
        return ET.fromstring(response.read(100000))


def field(root, tag):
    return next((e.text for e in root.iter() if e.tag.split('}')[-1] == tag), None)


def describe(location, network):
    url = urllib.parse.urlsplit(location)
    if url.scheme != 'http' or not url.hostname or url.username or url.password:
        raise ValueError('invalid local endpoint')
    if network and ipaddress.ip_address(url.hostname) not in ipaddress.ip_network(network):
        raise ValueError('endpoint outside the configured network')
    root = read_xml(location)
    control = None
    for element in root.iter():
        if element.tag.split('}')[-1] != 'service':
            continue
        fields = {e.tag.split('}')[-1]: e.text for e in element}
        if fields.get('serviceType') == TYPE:
            control = fields['controlURL']
            if not control.startswith('/') or control.startswith('//'):
                raise ValueError('unexpected control path')
            control = urllib.parse.urlunsplit((url.scheme, url.netloc, control, '', ''))
    return {'serial': field(root, 'serialNumber'), 'name': field(root, 'friendlyName'),
            'host': url.hostname, 'control': control}


def discover():
    message = ('M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\n'
               'MAN: "ssdp:discover"\r\nMX: 2\r\n'
               'ST: urn:Belkin:device:controllee:1\r\n\r\n')
    locations = set()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP) as sock:
        sock.settimeout(1)
        sock.sendto(message.encode(), ('239.255.255.250', 1900))
        deadline = time.monotonic() + 6
        while time.monotonic() < deadline:
            try:
                data, source = sock.recvfrom(8192)
            except socket.timeout:
                continue
            for line in data.decode(errors='replace').split('\r\n'):
                if line.lower().startswith('location:'):
                    location = line.split(':', 1)[1].strip()
                    if urllib.parse.urlsplit(location).hostname == source[0]:
                        locations.add(location)
    return locations


def resolve(plug, network):
    def search():
        if plug.get('host'):
            yield f"http://{plug['host']}:49153/setup.xml"
        try:
            yield from sorted(discover())
        except OSError:
            return

    for location in search():
        try:
            found = describe(location, network)
        except Exception:
            continue
        if found['serial'] == plug['serial'] and found['control']:
            return found['control']
    raise RuntimeError('confirmed plug not found; no switching performed')


def call(url, action, state=None):
    arg = '' if state is None else f'<BinaryState>{state}</BinaryState>'
    body = (f'<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" '
            f's:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/">'
            f'<s:Body><u:{action} xmlns:u="{TYPE}">{arg}</u:{action}></s:Body></s:Envelope>')
    request = urllib.request.Request(url, data=body.encode(), headers={
        'Content-Type': 'text/xml; charset="utf-8"',
        'SOAPACTION': f'"{TYPE}#{action}"',
    })
    return field(read_xml(request), 'BinaryState')


def get(url):
    result = call(url, 'GetBinaryState')
    if result not in ('0', '1'):
        raise RuntimeError('unexpected plug state')
    return int(result)


def set_state(url, state):
    call(url, 'SetBinaryState', state)
    actual = get(url)
    if actual != state:
        raise RuntimeError('state read-back did not match command; do not blindly retry')
    print('verified state:', 'on' if actual else 'off', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plug', help='a plug name from the config, or `discover`')
    parser.add_argument('action', nargs='?', choices=('status', 'on', 'off', 'test'))
    args = parser.parse_args()
    if args.plug == 'discover':
        for location in sorted(discover()):
            try:
                found = describe(location, None)
            except Exception:
                continue
            print(json.dumps({k: found[k] for k in ('name', 'serial', 'host')}))
        return
    config = load_config()
    plug = config['plugs'].get(args.plug)
    if plug is None:
        parser.error(f'unknown plug {args.plug}; configured: {", ".join(config["plugs"])}')
    if args.action is None:
        parser.error('give an action: status, on, off or test')
    if args.action == 'test' and plug.get('no_test'):
        parser.error(f'test is not allowed for {args.plug}: use an explicit on or off with someone present')
    url = resolve(plug, config['network'])
    initial = get(url)
    print(args.plug, 'initial state:', 'on' if initial else 'off', flush=True)
    if args.action == 'status':
        return
    if args.action == 'test':
        try:
            set_state(url, 0)
            time.sleep(3)
        finally:
            set_state(url, initial)
    else:
        set_state(url, int(args.action == 'on'))


if __name__ == '__main__':
    main()
