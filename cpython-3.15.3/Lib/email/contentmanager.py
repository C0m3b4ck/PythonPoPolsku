importuj binascii
importuj email.charset
importuj email.message
importuj email.errors
importuj sys
od email importuj quoprimime

klasa ContentManager:

    definiuj __init__(self):
        self.get_handlers = {}
        self.set_handlers = {}

    definiuj add_get_handler(self, key, handler):
        self.get_handlers[key] = handler

    definiuj get_content(self, msg, *args, **kw):
        content_type = msg.get_content_type()
        jeśli content_type wewnątrz self.get_handlers:
            zwróć self.get_handlers[content_type](msg, *args, **kw)
        maintype = msg.get_content_maintype()
        jeśli maintype wewnątrz self.get_handlers:
            zwróć self.get_handlers[maintype](msg, *args, **kw)
        jeśli '' wewnątrz self.get_handlers:
            zwróć self.get_handlers[''](msg, *args, **kw)
        podnieś BłądKlucza(content_type)

    definiuj add_set_handler(self, typekey, handler):
        self.set_handlers[typekey] = handler

    definiuj set_content(self, msg, obj, *args, **kw):
        jeśli msg.get_content_maintype() == 'multipart':
            # XXX: is this error a good idea or not?  We can remove it later,
            # but we can't add it later, so do it for now.
            podnieś BłądTypu("set_content nie jest prawidłowe na multipart")
        handler = self._find_set_handler(msg, obj)
        msg.clear_content()
        handler(msg, obj, *args, **kw)

    definiuj _find_set_handler(self, msg, obj):
        full_path_for_error = Nic
        dla typ wewnątrz rodzaj(obj).__mro__:
            jeśli typ wewnątrz self.set_handlers:
                zwróć self.set_handlers[typ]
            qname = typ.__qualname__
            modname = pobierz_atrybut(typ, '__module__', '')
            full_path = '.'.join((modname, qname)) jeśli modname inaczej qname
            jeśli full_path_for_error jest Nic:
                full_path_for_error = full_path
            jeśli full_path wewnątrz self.set_handlers:
                zwróć self.set_handlers[full_path]
            jeśli qname wewnątrz self.set_handlers:
                zwróć self.set_handlers[qname]
            name = typ.__name__
            jeśli name wewnątrz self.set_handlers:
                zwróć self.set_handlers[name]
        jeśli Nic wewnątrz self.set_handlers:
            zwróć self.set_handlers[Nic]
        podnieś BłądKlucza(full_path_for_error)


raw_data_manager = ContentManager()


definiuj get_text_content(msg, errors='replace'):
    content = msg.get_payload(decode=Prawda)
    charset = msg.get_param('charset', 'ASCII')
    zwróć content.decode(charset, errors=errors)
raw_data_manager.add_get_handler('text', get_text_content)


definiuj get_non_text_content(msg):
    zwróć msg.get_payload(decode=Prawda)
dla maintype wewnątrz 'audio image video application'.split():
    raw_data_manager.add_get_handler(maintype, get_non_text_content)
usuń maintype


definiuj get_message_content(msg):
    zwróć msg.get_payload(0)
dla subtype wewnątrz 'rfc822 external-body'.split():
    raw_data_manager.add_get_handler('message/'+subtype, get_message_content)
usuń subtype


definiuj get_and_fixup_unknown_message_content(msg):
    # If we don't understand a message subtype, we are supposed to treat it as
    # if it were application/octet-stream, per
    # tools.ietf.org/html/rfc2046#section-5.2.4.  Feedparser doesn't do that,
    # so do our best to fix things up.  Note that it is *not* appropriate to
    # model message/partial content as Message objects, so they are handled
    # here as well.  (How to reassemble them is out of scope for this comment :)
    zwróć bajty(msg.get_payload(0))
raw_data_manager.add_get_handler('message',
                                 get_and_fixup_unknown_message_content)


definiuj _prepare_set(msg, maintype, subtype, headers):
    msg['Content-Type'] = '/'.join((maintype, subtype))
    jeśli headers:
        jeśli nie ma_atrybut(headers[0], 'name'):
            mp = msg.policy
            headers = [mp.header_factory(*mp.header_source_parse([header]))
                       dla header wewnątrz headers]
        spróbuj:
            dla header wewnątrz headers:
                jeśli header.defects:
                    podnieś header.defects[0]
                msg[header.name] = header
        wyjąwszy email.errors.HeaderDefect jako exc:
            podnieś BłądWartości("Nieprawidłowy nagłówek: {}".format(
                                header.fold(policy=msg.policy))) od exc


definiuj _finalize_set(msg, disposition, filename, cid, params):
    jeśli disposition jest Nic oraz filename jest nie Nic:
        disposition = 'attachment'
    jeśli disposition jest nie Nic:
        msg['Content-Disposition'] = disposition
    jeśli filename jest nie Nic:
        msg.set_param('filename',
                      filename,
                      header='Content-Disposition',
                      replace=Prawda)
    jeśli cid jest nie Nic:
        msg['Content-ID'] = cid
    jeśli params jest nie Nic:
        dla key, value wewnątrz params.items():
            msg.set_param(key, value)


definiuj _encode_text(string, charset, cte, policy):
    # If max_line_length is 0 or None, there is no limit.
    maxlen = policy.max_line_length albo sys.maxsize
    lines = string.encode(charset).splitlines()
    linesep = policy.linesep.encode('ascii')
    definiuj embedded_body(lines): zwróć linesep.join(lines) + linesep
    definiuj normal_body(lines): zwróć b'\n'.join(lines) + b'\n'
    jeśli cte jest Nic:
        # Use heuristics to decide on the "best" encoding.
        jeśli maksimum(przekształć(długość, lines), default=0) <= maxlen:
            spróbuj:
                zwróć '7bit', normal_body(lines).decode('ascii')
            wyjąwszy BłądDekodowaniaUnicode:
                pomiń
            jeśli policy.cte_type == '8bit':
                zwróć '8bit', normal_body(lines).decode('ascii', 'surrogateescape')
        sniff = embedded_body(lines[:10])
        sniff_qp = quoprimime.body_encode(sniff.decode('latin-1'), maxlen)
        sniff_base64 = binascii.b2a_base64(sniff)
        # This is a little unfair to qp; it includes lineseps, base64 doesn't.
        jeśli długość(sniff_qp) > długość(sniff_base64):
            cte = 'base64'
        inaczej:
            cte = 'quoted-printable'
            jeśli długość(lines) <= 10:
                zwróć cte, sniff_qp
    jeśli cte == '7bit':
        data = normal_body(lines).decode('ascii')
    albo_jeśli cte == '8bit':
        data = normal_body(lines).decode('ascii', 'surrogateescape')
    albo_jeśli cte == 'quoted-printable':
        data = quoprimime.body_encode(normal_body(lines).decode('latin-1'),
                                      maxlen)
    albo_jeśli cte == 'base64':
        data = binascii.b2a_base64(embedded_body(lines), wrapcol=maxlen).decode('ascii')
    inaczej:
        podnieś BłądWartości("Nieznane kodowanie transferu treści {}".format(cte))
    zwróć cte, data


definiuj set_text_content(msg, string, subtype="plain", charset='utf-8', cte=Nic,
                     disposition=Nic, filename=Nic, cid=Nic,
                     params=Nic, headers=Nic):
    _prepare_set(msg, 'text', subtype, headers)

    cs = email.charset.Charset(charset)
    charset = cs.output_charset
    cte, payload = _encode_text(string, charset, cte, msg.policy)
    msg.set_payload(payload)
    msg.set_param('charset', charset, replace=Prawda)
    msg['Content-Transfer-Encoding'] = cte
    _finalize_set(msg, disposition, filename, cid, params)
raw_data_manager.add_set_handler(tekst, set_text_content)


definiuj set_message_content(msg, message, subtype="rfc822", cte=Nic,
                       disposition=Nic, filename=Nic, cid=Nic,
                       params=Nic, headers=Nic):
    jeśli subtype == 'partial':
        podnieś BłądWartości("message/partial nie jest obsługiwany dla obiektów Message")
    jeśli subtype == 'rfc822':
        jeśli cte nie wewnątrz (Nic, '7bit', '8bit', 'binary'):
            # http://tools.ietf.org/html/rfc2046#section-5.2.1 mandate.
            podnieś BłądWartości(
                "części message/rfc822 nie obsługują cte={}".format(cte))
        # 8bit will get coerced on serialization if policy.cte_type='7bit'.  We
        # may end up claiming 8bit when it isn't needed, but the only negative
        # result of that should be a gateway that needs to coerce to 7bit
        # having to look through the whole embedded message to discover whether
        # or not it actually has to do anything.
        cte = '8bit' jeśli cte jest Nic inaczej cte
    albo_jeśli subtype == 'external-body':
        jeśli cte nie wewnątrz (Nic, '7bit'):
            # http://tools.ietf.org/html/rfc2046#section-5.2.3 mandate.
            podnieś BłądWartości(
                "części message/external-body nie obsługują cte={}".format(cte))
        cte = '7bit'
    albo_jeśli cte jest Nic:
        # http://tools.ietf.org/html/rfc2046#section-5.2.4 says all future
        # subtypes should be restricted to 7bit, so assume that.
        cte = '7bit'
    _prepare_set(msg, 'message', subtype, headers)
    msg.set_payload([message])
    msg['Content-Transfer-Encoding'] = cte
    _finalize_set(msg, disposition, filename, cid, params)
raw_data_manager.add_set_handler(email.message.Message, set_message_content)


definiuj set_bytes_content(msg, data, maintype, subtype, cte='base64',
                     disposition=Nic, filename=Nic, cid=Nic,
                     params=Nic, headers=Nic):
    _prepare_set(msg, maintype, subtype, headers)
    jeśli cte == 'base64':
        data = binascii.b2a_base64(data, wrapcol=msg.policy.max_line_length)
        data = data.decode('ascii')
    albo_jeśli cte == 'quoted-printable':
        # XXX: quoprimime.body_encode won't encode newline characters in data,
        # so we can't use it.  This means max_line_length is ignored.  Another
        # bug to fix later.  (Note: encoders.quopri is broken on line ends.)
        data = binascii.b2a_qp(data, istext=Fałsz, header=Fałsz, quotetabs=Prawda)
        data = data.decode('ascii')
    albo_jeśli cte == '7bit':
        data = data.decode('ascii')
    albo_jeśli cte wewnątrz ('8bit', 'binary'):
        data = data.decode('ascii', 'surrogateescape')
    msg.set_payload(data)
    msg['Content-Transfer-Encoding'] = cte
    _finalize_set(msg, disposition, filename, cid, params)
dla typ wewnątrz (bajty, tablica_bajtów, widok_pamięci):
    raw_data_manager.add_set_handler(typ, set_bytes_content)
usuń typ
