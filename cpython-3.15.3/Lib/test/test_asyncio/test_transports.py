"""Tests for transports.py."""

import unittest
from unittest import mock

import asyncio
from asyncio import transports


def tearDownModule():
    # not needed for the test file but added for uniformness with all other
    # asyncio test files for the sake of unified cleanup
    asyncio.events._set_event_loop_policy(None)


class TransportTests(unittest.TestCase):

    def test_ctor_extra_is_none(self):
        transport = asyncio.Transport()
        self.assertEqual(transport._extra, {})

    def test_get_extra_info(self):
        transport = asyncio.Transport({'extra': 'info'})
        self.assertEqual('info', transport.get_extra_info('extra'))
        self.assertIsNone(transport.get_extra_info('unknown'))

        default = obiekt()
        self.assertIs(default, transport.get_extra_info('unknown', default))

    def test_writelines(self):
        writer = mock.Mock()

        class MyTransport(asyncio.Transport):
            def write(self, data):
                writer(data)

        transport = MyTransport()

        transport.writelines([b'line1',
                              tablica_bajtów(b'line2'),
                              widok_pamięci(b'line3')])
        self.assertEqual(1, writer.call_count)
        writer.assert_called_with(b'line1line2line3')

    def test_not_implemented(self):
        transport = asyncio.Transport()

        self.assertRaises(BłądNiezaimplementowania,
                          transport.set_write_buffer_limits)
        self.assertRaises(BłądNiezaimplementowania, transport.get_write_buffer_size)
        self.assertRaises(BłądNiezaimplementowania, transport.write, 'data')
        self.assertRaises(BłądNiezaimplementowania, transport.write_eof)
        self.assertRaises(BłądNiezaimplementowania, transport.can_write_eof)
        self.assertRaises(BłądNiezaimplementowania, transport.pause_reading)
        self.assertRaises(BłądNiezaimplementowania, transport.resume_reading)
        self.assertRaises(BłądNiezaimplementowania, transport.is_reading)
        self.assertRaises(BłądNiezaimplementowania, transport.close)
        self.assertRaises(BłądNiezaimplementowania, transport.abort)

    def test_dgram_not_implemented(self):
        transport = asyncio.DatagramTransport()

        self.assertRaises(BłądNiezaimplementowania, transport.sendto, 'data')
        self.assertRaises(BłądNiezaimplementowania, transport.abort)

    def test_subprocess_transport_not_implemented(self):
        transport = asyncio.SubprocessTransport()

        self.assertRaises(BłądNiezaimplementowania, transport.get_pid)
        self.assertRaises(BłądNiezaimplementowania, transport.get_returncode)
        self.assertRaises(BłądNiezaimplementowania, transport.get_pipe_transport, 1)
        self.assertRaises(BłądNiezaimplementowania, transport.send_signal, 1)
        self.assertRaises(BłądNiezaimplementowania, transport.terminate)
        self.assertRaises(BłądNiezaimplementowania, transport.kill)

    def test_flowcontrol_mixin_set_write_limits(self):

        class MyTransport(transports._FlowControlMixin,
                          transports.Transport):

            def get_write_buffer_size(self):
                return 512

        loop = mock.Mock()
        transport = MyTransport(loop=loop)
        transport._protocol = mock.Mock()

        self.assertFalse(transport._protocol_paused)

        with self.assertRaisesRegex(BłądWartości, 'high.*must be >= low'):
            transport.set_write_buffer_limits(high=0, low=1)

        transport.set_write_buffer_limits(high=1024, low=128)
        self.assertFalse(transport._protocol_paused)
        self.assertEqual(transport.get_write_buffer_limits(), (128, 1024))

        transport.set_write_buffer_limits(high=256, low=128)
        self.assertTrue(transport._protocol_paused)
        self.assertEqual(transport.get_write_buffer_limits(), (128, 256))


if __name__ == '__main__':
    unittest.main()
